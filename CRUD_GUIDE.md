# CRUD UI Guide - Manual Data Editing

## 🎉 New Feature: Edit Data Directly in the Dashboard!

You can now create, read, update, and delete entries directly from the web interface - no need for curl commands!

## 🚀 How to Use

### Viewing Details

1. Open your dashboard: **http://localhost:5001**
2. Click on any **month name** in the Monthly Overview table
3. A modal will open showing all entries for that month

### Understanding Entry Badges

Each entry shows its data source:

- **PDF** badge (blue) = Extracted from PDF documents
- **Manual** badge (yellow) = Manually added by you
- **Edited** badge (pink) = Originally from PDF but you've edited it

### Adding New Entries

#### Add Invoice
1. Click a month name to open the details modal
2. In the "Invoices" section, click **"+ Add Invoice"**
3. Fill in the form:
   - Invoice Number (required, e.g., E-HG-2025-050)
   - Date (required)
   - Client name
   - Net Amount, VAT Amount, Gross Amount (required)
   - VAT Rate (default: 27%)
   - Notes (optional - add your comments)
4. Click **"Add Invoice"**
5. The dashboard will refresh automatically

#### Add NAV Obligation
1. Click a month name to open the details modal
2. In the "NAV Obligations" section, click **"+ Add Obligation"**
3. Fill in the tax amounts:
   - ÁFA (VAT)
   - TB-járulék (Health insurance)
   - SZOCHO (Social contribution)
   - SZJA (Personal income tax)
   - Deadline (optional)
   - Notes (optional)
4. Click **"Add Obligation"**
5. Total is calculated automatically

#### Add Bank Payment
1. Click a month name to open the details modal
2. In the "Bank Payments" section, click **"+ Add Payment"**
3. Fill in the form:
   - Date (required)
   - Payment Type (ÁFA, TB, SZOCHO, SZJA, or Other NAV)
   - Amount (required)
   - Description (optional)
   - Notes (optional)
4. Click **"Add Payment"**

### Editing Existing Entries

1. Click a month name to open the details modal
2. Find the entry you want to edit
3. Click the **"✏️ Edit"** button on that entry
4. Update the fields in the form
5. Click **"Update [Type]"**
6. The entry is marked as "manual_edited" to protect it from PDF reloads

### Deleting Entries

1. Click a month name to open the details modal
2. Find the entry you want to delete
3. Click the **"🗑️ Delete"** button on that entry
4. Confirm the deletion
5. The entry is permanently removed

**⚠️ Warning:** Deleting is permanent! The entry won't come back even if you reload from PDFs.

## 💡 Use Cases

### Fixing Extraction Errors

**Problem:** An invoice amount was parsed incorrectly from PDF.

**Solution:**
1. Click the month
2. Find the invoice
3. Click "Edit"
4. Correct the amount
5. Add a note: "Corrected from PDF parsing error"
6. Save

Now the corrected amount is used in all calculations, and future PDF reloads won't overwrite it!

### Adding Missing Data

**Problem:** You made a payment that's not in your bank statement PDF yet.

**Solution:**
1. Click the month when you made the payment
2. Click "+ Add Payment"
3. Enter the payment details
4. Add a note: "Manual payment, not yet in bank statement"
5. Save

### Removing Duplicates

**Problem:** The PDF extraction created a duplicate entry.

**Solution:**
1. Click the month
2. Find the duplicate entry
3. Click "Delete"
4. Confirm

### Adding Quarterly Taxes

**Problem:** You have a quarterly tax payment that doesn't fit the monthly structure.

**Solution:**
1. Click the month when it's due
2. Click "+ Add Obligation" or "+ Add Payment"
3. Enter the details
4. Add a note: "Q3 quarterly payment"
5. Save

## 🎨 UI Features

### Modal Window

- **Header** shows the month and year
- **Three sections**: Invoices, Obligations, Payments
- Each section shows count and has "+ Add" button
- Entries are displayed as cards with all details visible

### Entry Cards

Each card shows:
- **Main info** (invoice number, client, payment type, etc.)
- **Amount** (prominently displayed on the right)
- **Metadata** (dates, tax breakdown, descriptions)
- **Notes** (if you've added any)
- **Data source badge** (PDF/Manual/Edited)
- **Action buttons** (Edit and Delete)

### Forms

Clean, user-friendly forms with:
- **Required fields** marked with *
- **Two-column layout** for related fields
- **Date pickers** for easy date selection
- **Dropdowns** for payment types
- **Textarea** for notes
- **Cancel** and **Save/Update** buttons

### Keyboard Shortcuts

- **ESC** key closes modals and forms
- **Click outside** modal to close it

## 🔒 Data Protection

### What Happens on PDF Reload?

When you click "🔄 Reload Data":

1. **PDF-extracted entries** (blue badge) → Updated with fresh data from PDFs
2. **Manual entries** (yellow badge) → **Not touched**, preserved as-is
3. **Edited entries** (pink badge) → **Not touched**, your edits are safe

This means you can:
- ✅ Fix errors without losing your corrections
- ✅ Add missing data permanently
- ✅ Reload PDFs to get new data without fear

## 📊 Impact on Dashboard

All changes you make are **immediately reflected** in:
- ✅ Stats cards (totals at the top)
- ✅ Monthly Overview table
- ✅ Running Totals table
- ✅ Debt calculations

The dashboard automatically refreshes after you add, edit, or delete an entry.

## 🎓 Pro Tips

### Tip 1: Use Notes Effectively

Add context to your manual entries:
```
"Invoice from verbal agreement, PDF to be issued later"
"Corrected: Client confirmed actual amount was 150,000 not 15,000"
"Quarterly payment split across Q2 months"
"Emergency tax payment, confirmed with accountant"
```

### Tip 2: Review Before Deleting

Before deleting a PDF-extracted entry, make sure it's truly wrong. Sometimes it's better to edit and add a note explaining why it differs from the PDF.

### Tip 3: Mark Verified Entries

After manually checking an entry against your source documents, edit it and add a note:
```
"Verified against original invoice - 2025-01-12"
```

### Tip 4: Batch Operations

When adding multiple missing entries for a month:
1. Keep the modal open
2. Add all entries one by one
3. The form appears for each new entry
4. After the last one, close the modal to see updated totals

### Tip 5: Check Data Source Badges

- If you see many **Edited** badges, consider if the PDF extraction needs improvement
- If you see many **Manual** badges, you might have missing source documents

## 🐛 Troubleshooting

### Changes Not Showing

**Problem:** Made changes but don't see them in the table.

**Solution:** 
- The page should auto-refresh, but if not, close the modal and reopen it
- Or click "🔄 Reload Data" to refresh everything

### Form Won't Submit

**Problem:** Click save but nothing happens.

**Solution:**
- Check for required fields (marked with *)
- Look for error messages
- Check browser console (F12) for errors
- Verify amounts are valid numbers

### Can't Edit Entry

**Problem:** Edit button doesn't work.

**Solution:**
- Make sure the app is running
- Check browser console for JavaScript errors
- Try refreshing the page (F5)

### Deleted Wrong Entry

**Problem:** Accidentally deleted an important entry.

**Solution:**
- If it was PDF-extracted: Click "🔄 Reload Data" to restore from PDFs
- If it was manual: You'll need to re-add it manually (deletions are permanent)
- **Tip:** Always confirm the entry name before deleting!

## 📱 Mobile Support

The CRUD UI is responsive and works on mobile devices:
- Forms adapt to smaller screens
- Two-column layouts become single-column
- Touch-friendly buttons
- Modals fit mobile viewports

## 🔮 Future Enhancements

Possible future improvements:
- Bulk import from CSV/Excel
- Duplicate detection warnings
- Audit log showing who changed what
- Undo/redo functionality
- Entry templates for recurring transactions

## ✅ Quick Reference

| Action | Steps |
|--------|-------|
| View details | Click month name in table |
| Add entry | Open month → Click "+ Add [Type]" → Fill form → Save |
| Edit entry | Open month → Click "✏️ Edit" → Update form → Save |
| Delete entry | Open month → Click "🗑️ Delete" → Confirm |
| Close modal | Click X, click outside, or press ESC |
| Cancel form | Click "Cancel" or press ESC |

## 🎉 Summary

You now have full control over your financial data:
- ✏️ **Edit** any entry to fix errors
- ➕ **Add** missing transactions
- 🗑️ **Delete** duplicates or mistakes
- 🔒 **Protected** from PDF overwrites
- 📊 **Immediate** dashboard updates
- 💾 **Permanent** storage in database

No more need for curl commands or SQL queries - everything is accessible through the beautiful web interface!

---

**Enjoy your enhanced Business Finance Tracker!** 🚀

**Questions or Issues?** Check TROUBLESHOOTING.md or QUICK_REFERENCE.md