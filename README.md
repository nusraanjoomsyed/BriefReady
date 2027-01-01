# BriefReady frontend

## Open it
Unzip, then double-click `index.html`. No install needed.

## Change the code
Needs Node.js 18 or newer.

    npm install
    npm start        # http://localhost:5173, rebuilds on save
    npm run build    # updates dist/app.js

## Files
- `src/pages/`  Landing, New request, Analysis/Clarifications/Checklist, Brief, History and other lists
- `src/services/analyzer.js`  rule-based stand-in for the AI; replace with your backend call
- `src/services/export.js`  copy, PDF and Excel (CSV) export
- `styles.css`  theme
- `assets/`  background and hero artwork taken from your design, Source Sans 3 font (OFL licence included)

## Notes
- Data is stored in this browser only (localStorage).
- Add your contact email in `src/pages/Landing.jsx` (`CONTACT_EMAIL`).
