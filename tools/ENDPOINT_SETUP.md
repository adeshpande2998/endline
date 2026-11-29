# One-time setup of the online receiver (about 5 minutes)

Use your university Google account.

1. Go to https://script.google.com and click **New project**. Name it `endline receiver`.
2. Delete the sample code and paste the whole of `endline_endpoint.gs`. Click the save icon.
3. Click **Deploy > New deployment**. Click the gear next to "Select type" and choose **Web app**.
   - Description: `endline v1`
   - Execute as: **Me**
   - Who has access: **Anyone**
4. Click **Deploy**. Google asks you to authorise (Drive and Sheets access for your own account). Choose your account, **Advanced > Go to endline receiver (unsafe) > Allow**. This is normal for your own script.
5. Copy the **Web app URL** (it ends in `/exec`) and send it to Claude. It goes into the app's `CONFIG.endpoint`.
6. Test: open the URL in a browser. You should see `{"ok":true,"service":"endline","version":1}`.

What happens next:
- The first finished session creates a Drive folder `endline_data` and a Sheet `endline_sessions` in your Drive.
- Optional: paste the list of valid participant IDs into the **Roster** tab (column A, one per row). Sessions with other IDs are still saved but flagged `NOT_IN_ROSTER`.
- Flags in the Sessions tab: `DUPLICATE` (the same ID arrived more than once; all copies are kept and flagged), `NOT_IN_ROSTER`, `NO_QR_RECORD` (a parent-device session with no QR code logged for that ID).

If you change the script later: **Deploy > Manage deployments > edit (pencil) > Version: New version > Deploy**. The URL stays the same.
