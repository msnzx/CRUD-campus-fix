# CampusFix user guide

Live site: **https://campusfizz.netlify.app**

- [For students](#for-students): sign in, report a problem, track it, exchange messages
- [For staff](#for-staff): work the queue, handle duplicates, claim, update, resolve
- [Common questions](#common-questions)

> **In an emergency, do not wait for a ticket.** Call **911** or Campus Safety at **(973) 618-3259**.

The screenshots use demo accounts and made-up reports.

---

## For students

### 1. Sign in

1. Open the live site and choose **Log in**, or **Sign up** if you are new.
2. Enter your Caldwell email and password. Accounts must use a `@caldwell.edu` address, and passwords need at least 8 characters.
3. Forgot your password? Choose **Forgot password?** on the sign-in page.

![Sign-in page with email and password fields](images/sign-in.png)

Every new account starts as a student account.

### 2. Report a problem

Choose **Report an issue**. The form has three steps.

**Step 1: what happened**

1. Add a photo if you can: **Choose a photo** or **Use camera**. Photos can be JPEG, PNG, WebP, GIF or HEIC, up to 10 MB.
2. Fill in **What's the problem?** and **Describe it**. Say what you see, when it started and what you already tried.
3. In Chrome you can choose **Speak instead of typing**. Check the text before you send it.
4. Leave **Category** on "Not sure — let CampusFix decide" unless you know it.
5. Choose **Continue to location**.

![Step 1 of the report form, filled in with a projector problem](images/report-1-issue.png)

**Step 2: where it is**

1. Pick the **Building** and **Floor**.
2. Type the **Room number**, or choose **No room number (N/A)**.
3. On Werner Hall floors 1 to 3 and Raymond Hall floor 2, you can click the room on the floor plan instead.
4. Check the **Area type**, then choose **Review report**.

![Step 2 of the report form, with room 205 selected on the Raymond Hall floor plan](images/report-2-location.png)

**Step 3: review and send**

Check the details and choose **Submit ticket**. Use **← Edit location** to go back.

![Step 3 of the report form, showing the issue, category, location and photo](images/report-3-review.png)

**If it sounds like an emergency**

Words such as "smoke", "gas" or "flood" show a red warning while you type. Before the report is sent, you are asked to call first. Choose **I've called — file the report** to send it to Campus Safety at top priority.

![Red emergency warning above the report form](images/emergency.png)

### 3. Track your report

Open **My tickets** to see your reports, and select one for its details. You can only see your own reports.

![My tickets page for a demo student with one projector report](images/my-tickets.png)

The ticket page shows the status, the department it was sent to and why.

![Ticket page showing a projector report routed to IT](images/ticket-routed.png)

| Status | What it means |
|---|---|
| New | Your report is saved and waiting to be routed |
| Needs Review | A person needs to check where it should go |
| Routed, awaiting staff | It reached a department, but nobody has taken it yet |
| Assigned | A staff member has it. In the **My tickets** list this can also mean it has only reached the department |
| In Progress | Work has started |
| Waiting for User | Staff need something from you |
| Resolved | Staff say it is fixed |
| Closed | Finished. Resolved tickets close by themselves after 7 days |

On the ticket page you can also:

- add a photo while the ticket is open, with **+ Add photo**
- withdraw the report before it is assigned, with **Withdraw ticket**
- ask for it to be reopened within 7 days of being resolved, with **Request reopen**. An administrator approves or declines it.

![Resolved ticket showing what was done and the Request reopen button](images/ticket-resolved.png)

### 4. Messages

Messages are a private conversation with the staff member handling your ticket.

1. Staff write first. You can reply after that.
2. Read and reply on the ticket page, or open **Messages** to see all your conversations.
3. You cannot send messages once a ticket is closed.

![Conversation between a student and the assigned staff member](images/messages.png)

---

## For staff

Staff see extra pages: **Queue**, **Map** and **Analytics**. A system administrator has to give you staff access.

### 1. Work the queue

Open **Queue** to see the tickets for your department. System administrators see every department.

- Search by ticket number, title or description.
- Filter by assignment, status, department, priority or building.
- Sort by newest, oldest or highest priority.
- Keep **Open tickets only** ticked to hide finished work.

![Department queue filtered to Raymond Hall, with one projector problem reported 41 times](images/staff-queue-grouped.png)

### 2. Check for duplicates

When open reports come from the same room or spot within 2 hours of each other, the queue groups them under the first report.

1. Look for the **N reports of this problem** badge.
2. Choose **Show N possible duplicates** to open the group.

![Duplicate group opened, showing separate tickets marked as possible duplicates](images/staff-duplicates-open.png)

This is only a hint: it compares place and time, not what the problem is, so two different problems in one room can be grouped. Each report stays a separate ticket, so **update and resolve each one**.

### 3. Claim a ticket

1. Open the ticket and read the description, photos and location.
2. Choose **Claim** to assign it to yourself, or pick a colleague under **Assign to**.
3. If a colleague already has it, **Take over** moves it to you. **Unassign** releases it.

![Staff actions on an unclaimed ticket, including Claim, Transfer and Resolve](images/staff-claim.png)

If the ticket has no department yet, choose **Route to department** first. Moving a ticket to another department with **Transfer** needs a department or system administrator.

### 4. Update it

- **Status:** choose **Move to In Progress** when you start, and **Move to Waiting For User** when you need an answer.
- **Priority:** change it from the list if the suggested priority is wrong.
- **Messages:** write to the requester. Only the assigned staff member can start the conversation.
- **Internal notes:** leave notes for your team. The requester never sees these.

![Staff actions on a ticket in progress](images/staff-actions.png)

### 5. Resolve it

1. Choose **Resolve**.
2. Fill in **What was done?** in plain words. The requester can read it.
3. Choose **Resolve** again to confirm. The requester is notified and has 7 days to ask for a reopen.

![Resolve window with the What was done box filled in](images/staff-resolve.png)

---

## Common questions

**Why does my report still say "New"?**
Reports are sorted by a local AI worker, which usually takes under a minute. If many reports arrive together or the worker is off, the page says routing is delayed. Your report is saved either way.

**Why did the wording of my report change?**
The AI tidies the title and description for staff. Your original wording is kept.

**Does the AI look at my photo?**
No. Photos are for the staff who handle the ticket.

**Can other students see my report?**
No. The database only returns your own tickets to you.
