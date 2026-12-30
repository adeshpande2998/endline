/**
 * Endline receiver: Google Apps Script web app.
 * Receives finished sessions (and "QR generated" events) from the endline web app and stores them in
 *   - a Google Drive folder "endline_data": one .json (full log) and one _screens.csv per session
 *   - a Google Sheet "endline_sessions": tab Sessions (one row per session), tab QR (one row per QR code
 *     the enumerator generated), tab Roster (optional list of valid participant IDs, column A)
 * No secret is stored in the web app. The script never rejects data (so nothing is lost);
 * instead it FLAGS: DUPLICATE (same ID received more than once), NOT_IN_ROSTER, NO_QR_RECORD.
 * Setup: see ENDPOINT_SETUP.md.
 */
const SHEET_TITLE = "endline_sessions";
const FOLDER_TITLE = "endline_data";
const HEAD = ["received_at","pid","enumerator","mode","app_version","started_at","finished_at","language",
  "n_screens","session_key","flags","json_file","csv_file","device","qr_generated_at","toybox","effort","dal_grams","item",
  "drawn_item","pushed","price","bought","effort_restarts","effort_back_blocked","effort_left_app"];
const FLAG_COL = HEAD.indexOf("flags") + 1, KEY_COL = HEAD.indexOf("session_key") + 1, PID_COL = HEAD.indexOf("pid") + 1;

// Optional: put the ID of an existing Google Sheet here (the long code in its address, between /d/ and /edit).
// The script then uses that sheet and adds the tabs it needs (Sessions, QR, Roster). Leave "" to create a new sheet.
const SHEET_ID = "1eoJ4cELQsh3ZoJ2y5WGwdjxR-dRhPMWu0prXjqMTndI";

function ensureTab_(ss, name, header) {
  let sh = ss.getSheetByName(name);
  if (!sh) {
    const first = ss.getSheets()[0];
    if (first.getLastRow() === 0 && ss.getSheets().length === 1 && /^(Sheet1|Sheet 1|Blad1)$/.test(first.getName())) { sh = first; sh.setName(name); }
    else sh = ss.insertSheet(name);
  }
  if (sh.getLastRow() === 0) { sh.appendRow(header); sh.setFrozenRows(1); }
  else {                                                          // add headings for columns added since the tab was made
    const have = sh.getLastColumn();
    if (have < header.length) {
      if (sh.getMaxColumns() < header.length) sh.insertColumnsAfter(sh.getMaxColumns(), header.length - sh.getMaxColumns());
      sh.getRange(1, have + 1, 1, header.length - have).setValues([header.slice(have)]);
    }
  }
  return sh;
}
function store_() {
  const p = PropertiesService.getScriptProperties();
  let ss, folder;
  const id = SHEET_ID || p.getProperty("SHEET_ID");
  if (id) ss = SpreadsheetApp.openById(id);
  else { ss = SpreadsheetApp.create(SHEET_TITLE); p.setProperty("SHEET_ID", ss.getId()); }
  ensureTab_(ss, "Sessions", HEAD);
  ensureTab_(ss, "QR", ["received_at","pid","enumerator","language","qr_generated_at","device","app_version"]);
  ensureTab_(ss, "Roster", ["pid"]);
  if (p.getProperty("FOLDER_ID")) folder = DriveApp.getFolderById(p.getProperty("FOLDER_ID"));
  else { folder = DriveApp.createFolder(FOLDER_TITLE); p.setProperty("FOLDER_ID", folder.getId()); }
  return { ss: ss, folder: folder };
}
function out_(o) { return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON); }
function doGet() { return out_({ ok: true, service: "endline", version: 2 }); }

function doPost(e) {
  const lock = LockService.getScriptLock();
  lock.waitLock(30000);
  try {
    const raw = (e.postData && e.postData.contents) || "";
    if (raw.length > 8e6) return out_({ ok: false, error: "too_big" });
    const d = JSON.parse(raw);
    if (!d.pid || !/^[A-Z]{3}[0-9]{3}$/.test(String(d.pid))) return out_({ ok: false, error: "bad_pid" });
    const st = store_();
    if (d.type === "qr_generated") return out_(qr_(st, d));
    if (d.type === "session") return out_(session_(st, d));
    return out_({ ok: false, error: "unknown_type" });
  } catch (err) {
    return out_({ ok: false, error: String(err) });
  } finally { lock.releaseLock(); }
}

function qr_(st, d) {
  st.ss.getSheetByName("QR").appendRow([new Date(), d.pid, d.enu || "", d.lang || "", d.at || "", d.device || "", d.app || ""]);
  return { ok: true };
}

function column_(sheet, col) {
  const n = sheet.getLastRow();
  return n < 2 ? [] : sheet.getRange(2, col, n - 1, 1).getValues().map(function (r) { return String(r[0]); });
}

function session_(st, d) {
  const sh = st.ss.getSheetByName("Sessions");
  const keys = column_(sh, KEY_COL);
  if (keys.indexOf(String(d.key)) >= 0) return { ok: true, already: true };        // retry of a session we already have
  const s = d.session || {};
  const stamp = Utilities.formatDate(new Date(), "UTC", "yyyyMMdd-HHmmss");
  const base = d.pid + "_" + stamp + "_" + Utilities.getUuid().slice(0, 6);
  const jf = st.folder.createFile(base + ".json", JSON.stringify(s), "application/json");
  const cf = st.folder.createFile(base + "_screens.csv", d.csv || "", "text/csv");
  const flags = [];
  const pids = column_(sh, PID_COL);
  const earlier = [];
  pids.forEach(function (p, i) { if (p === d.pid) earlier.push(i + 2); });
  if (earlier.length) {
    flags.push("DUPLICATE");
    earlier.forEach(function (row) {                                                // mark the earlier rows too
      const c = sh.getRange(row, FLAG_COL), v = String(c.getValue());
      if (v.indexOf("DUPLICATE") < 0) c.setValue((v ? v + " " : "") + "DUPLICATE");
    });
  }
  const roster = column_(st.ss.getSheetByName("Roster"), 1).filter(String);
  if (roster.length && roster.indexOf(d.pid) < 0) flags.push("NOT_IN_ROSTER");
  const qrs = column_(st.ss.getSheetByName("QR"), 2);
  if (s.mode === "parent_device" && qrs.indexOf(d.pid) < 0) flags.push("NO_QR_RECORD");
  const pay = s.payments || {};
  const dr = s.draw || {};
  const blank = function (v) { return v === undefined || v === null ? "" : v; };
  const real = (s.effortRuns || []).filter(function (r) { return !r.practice; });   // empty for app versions that did not log runs
  const total = function (k) { return real.length ? real.reduce(function (a, r) { return a + (r[k] || 0); }, 0) : ""; };
  sh.appendRow([new Date(), d.pid, s.enumerator || "", s.mode || "", s.appVersion || "", s.startedAt || "", s.finished || "",
    s.lang || "", (s.screens || []).length, String(d.key), flags.join(" "), jf.getUrl(), cf.getUrl(),
    String(s.tablet || "").slice(0, 120), (s.launch && s.launch.qrGeneratedAt) || "",
    JSON.stringify(pay.toybox === undefined ? "" : pay.toybox), pay.effort === undefined ? "" : JSON.stringify(pay.effort),
    pay.dalGrams === undefined ? "" : pay.dalGrams, pay.item || "",
    blank(dr.listKey), blank(dr.push), blank(dr.price), blank(dr.bought),
    real.length ? real.length - 1 : "", total("backBlocked"), total("left")]);
  return { ok: true, duplicate: earlier.length > 0, flags: flags };
}
