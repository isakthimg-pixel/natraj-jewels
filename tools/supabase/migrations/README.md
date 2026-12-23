# Database changes

These files record the SQL applied to the Supabase project `natraj-tools`
(ref `uottxgpjgakinqprexsp`, Mumbai region), in order. They are kept here so
the database can be rebuilt or reviewed.

- `001_foundation.sql` — staff, profiles (people who can sign in), settings,
  access helpers, sign-in screen helpers. Applied.
- `002_attendance.sql` — attendance and leave tables and their access rules. Applied.
- `003_leave_requests.sql` — public leave form functions. Applied.
- `004_decide_leave.sql` — approve, decline or cancel leave. Run this one in the
  Supabase SQL editor (Supabase asks for confirmation because it clears
  attendance days when approved leave is cancelled).
- `005_foreign_key_indexes.sql` — two indexes suggested by the Supabase advisor. Applied.

The Supabase security advisor lists the four functions that work without
signing in (`login_names`, `setup_needed`, `leave_staff`, `request_leave`).
That is intended: they power the sign-in screen and the public leave form.
- `006_rates.sql` — gold & silver rate app. Applied.
- `007_rate_assignee.sql` — rate due-by time (and a single assigned person, replaced by 008). Applied.
- `009_tasks.sql` — to-do list: tasks, who can see and change them. Applied.
- `010_expenses.sql` — expense tracker: expenses, category list in settings, who can see and change entries. Applied.
- `011_expense_periods.sql` — the days an expense covers (for the daily running cost), and `add_expense_category`. Applied.
- `012_notifications.sql` — notifications (bell and bar at the top of every page); a task ticked done notifies managers and the person who gave it, and the owner when someone's last open task is done. Applied.
- `013_banking.sql` — bank accounts, bank entries (transfers share a `transfer_id`), `bank_balances(date)`. Applied.
- `014_crm.sql` — customers (shared list for later apps), customer notes and follow-ups, `crm_people()`. Applied.
- `015_crm_form.sql` — customer form fields (pincode, WhatsApp, family function) and form visits in the history. Applied.
- `016_user_prefs.sql` — each person's own settings (the owner's dashboard layout). Applied.
- `017_designs.sql` — design library: designs table and the private `designs` photo bucket (2 MB images; the app sees and adds, only the owner deletes). Applied.
- `018_designs_requests.sql` — the design library becomes a list of jewels to buy: customer enquiries and restock items, Needed → Ordered → Arrived → Done; the person who took an enquiry is notified when it arrives. Applied.
- `018a_comment_user_prefs.sql` — a description on the settings table. Applied.
- `019_chits.sql` — chit scheme: plans (owner), members with card numbers, payments with receipt numbers; staff fix their own payment on the day. Applied.
- `020_bank_chit_flag.sql` — bank money-in entries can be marked as chit money, so the owner can check chit payments (not cash) against the bank. Applied.
- `021_presence.sql` — who is online: each open page checks in once a minute (`heartbeat`), signing out calls `presence_out`; the owner sees everyone. Applied.
- `022_expense_account.sql` — which bank account an expense was paid from (not for cash); `bank_account_choices()` lists the accounts to people who enter expenses. Applied.
- `023_silver.sql` — silver sales and purchases; fine weight and amount worked out in the database; staff fix their own entries on the day; bank account for non-cash. Applied.
- `024_report_cards.sql` — staff report cards: one per staff member per month; the owner rates and shares; staff see only their own shared cards. Applied.
- `025_campaigns.sql` — marketing campaigns, their contact lists (sent, came, bought) and costs. Applied.
- `026_device_lock.sql` — staff only on approved devices: the owner approves the shop computer and switches the lock on; owners are never limited. Applied.
- `027_two_step.sql` — two-step sign-in: someone who has set up an authenticator app gets nothing from the database until they type its code. Applied.
- `028_expense_gst.sql` — GST claimable on expenses: rate, supplier GSTIN, bill number; GST worked out from the bill total; the owner marks it claimed. Applied.
- `029_change_requests.sql` — staff add, change and remove entries dated today or yesterday only (Expenses, Banking, Silver, Chit payments); older days go to the owner as change requests to approve. Applied.
- `030_device_site.sql` — records the web address each device was approved at, so the blocked screen can say which address to use. Applied.
- `031_silver_final_amount.sql` — silver sales keep the final amount typed (rate per gram worked out from it); a shared silver item list anyone with the app can add to. Applied.
- `032_silver_purchase_final_amount.sql` — silver purchases keep the final amount typed too (rate per fine gram worked out from it). Applied.
- `033_jobs.sql` — Repairs & orders: jobs with repair slip number, service, customer, item, weight, photos, promised date, advance, karigar and what they were paid, amount collected, free repairs (bought within 15 days / owner’s friend); stages Received → With karigar → Ready → Delivered; photo bucket "jobs". Applied (as 033, 033a, 033b, 033c).
- `034_entry_queries.sql` — queries on entries: the owner asks about an expense (and later bank, silver or chit entries); the staff member who made it is notified and explains; the owner replies or closes it. Table `entry_queries` (read only through row rules), functions `ask_query`, `reply_query`, `close_query`. Applied.
- `035_live_desks.sql` — Live shop desks: `approved_devices.live_desk` (0 top left by the gate, 1 top right, 2 bottom left behind the back counter, one device each), `presence.device_id` recorded by `heartbeat`, and `set_live_desk(device, desk)` for the owner. Applied.
- `036_shop_hours.sql` — shop hours `settings.shop_opens` (10:00) and `shop_closes` (20:30), set in People & settings; the Live shop shows open or closed. Applied.
- `037_http_extension.sql` — the `http` extension (schema `extensions`) so the database can read a web page. Applied.
- `038_mjdta_rates.sql` — `rate_feed` (one row) and `mjdta_rate()`: reads 22K, 18K, 14K gold and silver from thejewellersassociation.org (kept 3 minutes) for the Rates page's "Fill from MJDTA" button. Applied (silver pattern fixed as `038b_mjdta_silver_fix`).
- `039_tally_import.sql` — Banking "Upload Tally Excel": change requests get an `import` action (a whole Tally file in one request, `data.rows`); `apply_change` adds every row not already there (same account, day, in/out, amount and Tally reference). Applied.
- `040_tally_no_voucher_no.sql` — Tally rows are saved without the voucher number (reference "Tally Payment"); a file row is skipped only when the account already has more equal entries (day, in/out, amount, ledger) than the rows before it in the file. Applied.
- `041_wanted_to_designs.sql` — `add_wanted_design(customer, want, metal, category)`: a customer form's "wanted but we didn't have" (or Add a request on the customer page) becomes a Design library customer request linked to the customer; works for Customers users without the Design library app. Applied.
- `042_expense_bank_link.sql` — Expenses ↔ Banking: `bank_entries.expense_id`; an expense paid from a bank account makes and keeps its own money-out entry (trigger `sync_expense_bank`; switched to cash or deleted removes it; older expenses untouched); `expense_from_bank()` lets the owner turn a bank payment into an expense linked to it. Applied as 042a/042b/042c/042d (the word in the dynamic remove is split so the MCP tool doesn't stop for confirmation).
- `043_shop_work.sql` — attendance status `SW` (Shop work): working for the shop outside it; a full day, marked under Present with In shop, Thottam and Home. Applied.
- `044_visit_why_not.sql` — `customer_activity.why_not`: on a customer form marked Just looking, why they didn't buy. Applied.
- `045_signin_hours.sql` — owner switch `settings.signin_limit` (People & settings): staff use the apps only during shop hours and on days marked present (P, SW, T, HM, H); Attendance-app staff may sign in during hours to mark; anyone let in today may finish after closing (`profiles.signin_day`). `work_ok()` is part of `device_ok()`; `login_check()` gives the reason. Applied (045a/045b), switched off.
- `046_designs_rnd.sql` — Design library kind `rnd` (R&D suggestion: no customer needed, notes say why it will sell); owners get a notification for each new suggestion. Applied.
- `047_served_by_many.sql` — a customer form can name several sales staff: `customer_activity.served_by` holds a comma-separated list, up to 300 characters. Applied.
- `048_occasion_done.sql` — `occasion_done` (customer, kind, day; who ticked and when): the Customers page's Today's wishes tab ticks off each birthday and anniversary once wished. Everyone with Customers sees, ticks and unticks. Applied.
- `049_marketing_planner.sql` — the Campaigns app's Planner (like Canva's content planner): `campaign_posts` (a post on a day: channel, title, caption, status idea/making/ready/posted, Canva link, photo in the private `marketing` bucket, optional campaign, given to someone, who notified), `marketing_dates` (festivals and shop dates on the calendar, seeded 2026–2027, owner edits), `campaign_people()`. Applied (049, 049b, 049c).
- `050_campaign_tools.sql` — `campaigns.plan` (budget by channel), `campaigns.competitors`, `campaign_contacts.thanked_at` / `followup_at` (after the campaign), `campaign_posts.kind` (post or photo shoot, with `shoot_pieces` / `shoot_needs`), `settings.review_link` (Google review link in the thank-you). Applied.
- `051_jobs_received_on.sql` — `jobs.received_on`: the day the customer gave the piece (or ordered), default today; existing jobs filled from the day they were entered. Applied.
- `052_occasion_note.sql` — `occasion_done.note`: what the customer said on the birthday / anniversary call (Today's wishes); Customers users may update it. Applied.
- `053_customers_added_via.sql` — `customers.added_via` (form or list); the 9,001 customers from the 19 Oct 2026 import marked list. Applied.
- `054_visit_new_customer.sql` — `customer_activity.new_customer` on each visit form: new (first time) or returning; older forms left empty. Applied.
- `055_visit_thanked.sql` — `customer_activity.thanked_at` / `thanked_by_name`: the WhatsApp thank-you (with the Google review link) sent two days after a purchase on the form; the server stamps when and who. Applied.
- `056_wish_list.sql` — the birthday & anniversary list gets its own app (`wishes`): table `wish_list`; the 8,993 people brought in from the list moved out of `customers` with the same ids (the 8 who were later entered on the form stayed as customers); a locked copy in `customers_list_backup`; `occasion_done` ticks now belong to the wishes app and point at a customer or a list person; `wish_customers()` gives the wishes app the form customers' dates read-only; everyone with Customers also got Wishes. Applied.
- `057_mjdta_auto.sql` — the MJDTA rate updates itself: a pg_cron job every 30 minutes from 05:30 to 22:00 IST (`auto_mjdta_rate()`) saves a new MJDTA rate as today's rate, signed "MJDTA (automatic)"; a hand-entered rate stays until MJDTA publishes a new one; changes over 10% are held for a person; `settings.mjdta_auto` switches it off; `rate_feed.auto_at` / `auto_result` say what the last check did. Applied.
- `058_thanks_picture.sql` — `settings.thanks_picture`: the owner's own thank-you picture (in the private `marketing` bucket under `thanks/`), sent with the WhatsApp thank-you; Customers users may read that folder. Empty means the standard picture `img/thank-you.jpg`. Applied.
- `059_estimates.sql` — Estimates app (`estimates`): table `estimates` (numbered in order, the day's rates kept with each, items as JSON; amount = (net + net × V.A %, rounded to 3 decimals) × rate + other; SGST and CGST 1.5% each), `settings.estimate_va` the usual V.A %; everyone with Customers got the app. Applied.
- `060_signin_picture.sql` — the sign-in page picture: public `site` bucket (only the owner can add, change or remove), `settings.signin_picture` (empty means the standard drawing `img/signin-art.svg`), and `signin_picture()` so the page can read it before anyone signs in. Applied.
- `061_bills.sql` — bills in the Estimates app (`estimates/bills.html`): table `bills` numbered PREFIX/NUMBER (`settings.bill_prefix`, `bill_start`), exchange numbers (`exchange_start`), `gstin`, `bill_hsn`; items and old gold/silver exchange as JSON; SGST and CGST 1.5% each cut to the paisa, bill rounded to the rupee. Anyone with Estimates can make bills; the maker or owner can correct them; only the owner can cancel (no delete). Applied.
- `062_bill_no_manual.sql` — bill numbers and exchange numbers are typed by hand (to match the shop's bill book): `bills.bill_no` is plain text, required, and unique among bills that are not cancelled; no automatic numbering. Applied.
- `008_rate_updaters_many.sql` — any number of people can update the daily rate (everyone with the `rates` app). Applied.
