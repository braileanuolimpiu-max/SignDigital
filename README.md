# SignElectric

A Django web app for signing documents in the browser. Upload a PDF, a Word file or an
image, sign it yourself, or send it to other people to sign by email.

## Features

- Upload a **PDF**, a **Word file** (doc, docx) or an **image** (png, jpg) with one button
- Every page is shown in a scrollable editor, on desktop and on phones
- Add text in the Mr De Haviland handwriting font, in any colour
- Freehand drawing with an adjustable brush size and colour
- **Auto Place** finds where to sign (PDF and Word only) and puts the signature there
- **Multiple signing**: add placeholders and email each person a link to sign
- Download the signed document as a PDF
- **Accounts**: sign up and log in to use the app; a link sent by email confirms the
  address before the account works. People you send a document to sign from the email
  link without an account
- **My documents**: every document you signed or sent, how many people signed so far,
  who is still waiting, and the PDF with the signatures so far to view or download
- **Sent to me**: documents other people asked you to sign, found by your confirmed email,
  even ones sent before you had an account. Open them, see who signed, sign or download
- **Forgot password**: a link by email to choose a new password. Confirmation and password
  emails go to the same address at most once every 5 minutes
- **Your name as the signature**: sign up asks for your first and last name, and Auto Place
  writes it when you sign a document yourself
- **Login limit**: after 5 wrong passwords, that username is locked for 15 minutes on the
  computer that tried them, and one address can make at most 20 wrong tries in 15 minutes
- **Cancel and delete**: cancel a document that is still waiting (its signing links stop
  working), or delete a document and its files for good
- **Search and filters**: find documents by name or sender, and show only waiting, signed,
  declined or cancelled ones
- **Decline to sign**: a signer can press **Decline** and give a reason. The sender gets an
  email with the reason, and nobody can sign the document anymore
- **My account**: change your name (your signature) or your password, or delete your account
  together with every document you uploaded or sent
- **Private files**: uploaded files and page images are never public; only the owner, or a
  signer through their own link, can open them
- **Signers must log in (optional)**: when sending, tick "Signers must log in with their
  email to sign", so a forwarded link is useless without that person's account
- **Reminders**: one button emails everyone who has not signed yet (at most once per hour)
- Documents are never deleted automatically. Unfinished uploads stay on the dashboard as **Draft** until you finish or delete them
- Log in with your username or your email

## Tech stack

- **Backend:** Django 6.1 (Python 3.14)
- **Canvas / editor:** [Fabric.js 7](https://fabricjs.com/) (loaded from a CDN)
- **Signed PDF:** [PyMuPDF](https://pymupdf.readthedocs.io/) adds the signatures on top of the
  original PDF, so the text of the document stays real text (selectable and searchable)
- **PDF → image:** `pdf2image`, backed by [Poppler](https://poppler.freedesktop.org/)
- **Reading text and lines for Auto Place:** [PyMuPDF](https://pymupdf.readthedocs.io/)
- **Word → PDF:** [LibreOffice](https://www.libreoffice.org/) in headless mode
- **Images:** Pillow
- **Database:** SQLite (default)

## Prerequisites

- Python 3.12+
- **Poppler** — required by `pdf2image` to render PDF pages.
  - Windows: `winget install oschwartz10612.Poppler`. `POPPLER_PATH` in
    `config/settings.py` already points at the folder winget uses, for any Windows user.
    If you install another Poppler version, change the version number in that path.
  - macOS: `brew install poppler`
  - Linux: `sudo apt install poppler-utils`

  On macOS/Linux, Poppler is usually on the system `PATH`, so you can set
  `POPPLER_PATH = None` in `config/settings.py`.
- **LibreOffice** — required only for Word files.
  - Windows: `winget install TheDocumentFoundation.LibreOffice`. `LIBREOFFICE_PATH` in
    `config/settings.py` already points at
    `C:\Program Files\LibreOffice\program\soffice.com`.
  - macOS/Linux: install LibreOffice; `LIBREOFFICE_PATH` is `/usr/bin/soffice`.

  Without it, PDFs and images still work and Word uploads show a clear error.

## Setup

```bash
# 1. Clone
git clone <your-repo-url>
cd SignElectric

# 2. Create and activate a virtual environment
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Create the database (needed once, and again after pulling new migrations)
python manage.py migrate

# 5. Start the server on your local network
python manage.py runserver 0.0.0.0:8000
```

`0.0.0.0` makes the server reachable from every device on your Wi-Fi, not only this PC.
Find your PC's address with `ipconfig` (the "IPv4 Address" line, e.g. `192.168.18.92`)
and open `http://<that address>:8000/` on the PC or on your phone. Use this same address
as `SITE_URL` (see below), so the links in the emails point to it too.

Make sure the virtual environment is active first (your terminal line starts with `(venv)`).

If you see `no such table: documents_document`, you skipped step 4: run `python manage.py migrate`.

## Usage

1. Sign up and open the confirmation link from the email (without email settings, the link
   is printed in the terminal). Then click **Sign a new document**, pick a file and click
   **Sign only by me**.
2. In the editor, click **Auto Place** to put your signature where the document asks for it,
   or add text and draw your signature yourself.
3. Click **Sign** to download the signed PDF. It is also saved in **My documents**.

Upload limits (`MAX_UPLOAD_SIZE`, `MAX_PAGES`) are set in `config/settings.py`.

## Auto Place

Auto Place reads the text of PDF and Word files (images have no text, so the button is
hidden for them) and looks for places to sign:

- Labels like `Signature`, `Semnătura`, `Signed by`, `Sign here`, `Semnătura olografă`, `Подпись`,
  also with a few more words before the colon (`Signature / Date:`, `Signature of the employee:`)
- The line after the label, typed (`________`) or drawn by Word (underlined spaces), or the
  line right above it (`________` with `(signature)` under it)
- An empty box or table cell after or under the label, or the empty room under the label in a cell
- A `Signature` column in a table: one place in every row, named after the person in that row
- The signer's name: before the label, after a slash (`____ /Ion Pop/`), on the lines above it
  (`SRL Sugar Soft prin Ion Pop`, a company name, or a role like `Prestator`), or right under it.
  In two columns side by side, each label only takes the name from its own column
- Pages turned sideways in the PDF are read the way they are shown
- In **Multiple signing**, also lines with no label (typed or drawn), often with the name under them

It skips places that are already signed, lines inside tables, lines under text,
lines to write on (several lines one under another) and lines across the whole page.
The code is in `documents/autoplace.py`.

## Multiple signing and email

Click **Multiple signing** on the homepage, add placeholders (one per place someone signs,
or use **Auto Place**), then **Sign & send**. The sender is the email of your account. Each person gets one email with
a link; when they press **Sign**, their name is written into all their placeholders and the
signed PDF is emailed to the sender and everyone who has signed. **My documents** shows how
many people signed so far, lets you download the PDF at any time and send a reminder to the
people who have not signed yet.

Without email settings, emails are printed in the terminal. To send real emails with Gmail:

1. Turn on 2-Step Verification for the Google account, then create an app password at
   https://myaccount.google.com/apppasswords.
2. Create `config/local_settings.py` (git ignores it) with these three lines:
   ```python
   SITE_URL = 'http://192.168.18.92:8000'
   GMAIL_ADDRESS = 'your.address@gmail.com'
   GMAIL_APP_PASSWORD = 'the16letterspassword'
   ```
   - `SITE_URL`: the address people open on your Wi-Fi
     (your PC's IPv4 address from `ipconfig`, with `:8000`).
   - `GMAIL_APP_PASSWORD`: the app password, without spaces.

   Never commit this file: it holds your password. Restart the server after changing it.

## Running tests

```bash
python manage.py test documents
```

## Running it for other people

Out of the box the project runs in development mode. Before other people use it, add these
lines to `config/local_settings.py` (next to the email settings):

```python
SECRET_KEY = 'a long random text that nobody else knows'
DEBUG = False
```

- Make a secret key with
  `python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"`.
  With `DEBUG = False` the server refuses to start while the default key is still in use.
- With `DEBUG = False` visitors see short error pages instead of the code. To see the full
  error while developing, set `DEBUG = True` again.
- Only the addresses `localhost`, `127.0.0.1` and the one in `SITE_URL` are accepted. To
  accept more, add `EXTRA_ALLOWED_HOSTS = ['sign.example.com']`.
- When the site runs behind HTTPS, add `USE_HTTPS = True`. Cookies are then sent only over
  HTTPS and every `http://` address is sent to `https://`.
- The login limit counts wrong tries by the visitor's IP address. If the site runs behind a
  proxy (nginx, a load balancer), make sure Django gets the visitor's real address in `REMOTE_ADDR`, or every visitor will
  share the proxy's address.
