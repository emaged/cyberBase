# cyberBase

**LINK:** [project GitHub page](https://github.com/emaged/cyberBase)

A small Django banking application for the [Cyber Security Base project](https://cybersecuritybase.mooc.fi/module-3.1/). Users can register, view account balances, browse an address book, and transfer money.

The application intentionally includes five vulnerabilities from **OWASP Top 10:2021**. The fixes are included as commented code or instructions beside the vulnerable code. Run it locally with disposable demo data; it is not intended for deployment.

## Installation

### Requirements

- Python 3.12 or newer, with pip and virtual-environment support.
- A local copy of this repository, obtained by cloning it or downloading and extracting it.
- SQLite is used through Python; no separate database server is needed.

The existing development environment uses Python 3.15.2, Django 6.1.3, requests 2.34.2, and beautifulsoup4 4.15.0. The dependency commands below use those package versions.

### Create a Virtual Environment

Open a terminal in the repository root, `cyberBase`, which contains this README and the `owasp` directory.

**Linux / macOS**

Install Python3 using your operating system's package manager or [python.org](https://www.python.org/downloads/). On Linux, install the distribution's pip/venv packages if they are provided separately.

```bash
python3 -m venv .venv
source .venv/bin/activate
```

**Windows (Command Prompt)**

Install Python from [python.org](https://www.python.org/downloads/windows/), including pip and the Python launcher. Open Command Prompt in the repository root:

```bat
py -m venv .venv
.venv\Scripts\activate.bat
```

The remaining commands run in the activated environment on either platform. In a new terminal, activate the environment again before running them.

### Install Dependencies and Initialize the Application

```bash
python -m pip install "Django==6.1.3"
python -m pip install "requests==2.34.2" "beautifulsoup4==4.15.0"
cd owasp
python manage.py migrate
python manage.py shell < seed.py
python manage.py check
python manage.py runserver localhost:8000
```

Django runs the application. The requests and Beautiful Soup packages are used by the demonstration scripts.

Open [http://localhost:8000/](http://localhost:8000/). Use this hostname consistently: the HTTP demonstration scripts also target `localhost:8000`. Keep the server running while using those scripts.

### Demo Accounts and Resetting Data

[seed.py](owasp/seed.py) creates these deliberately weak demo credentials:

| Username | Password | Initial balance |
| -------- | -------- | --------------- |
| alice    | 12345    | 1000            |
| bob      | 12345    | 500             |
| charlie  | 12345    | 250             |

The seed script **deletes existing non-superuser users and their accounts**, then recreates the three users and balances. Superusers are preserved. Run it only when you want to reset demo data:

```bash
python manage.py shell < seed.py
```

All commands below assume the working directory is `cyberBase/owasp`. Use a second terminal with the virtual environment activated for commands while the server is running.

## Demonstrating and Fixing the Flaws

Screenshots are provided in the screenshots folder `cyberBase/screenshots` for each flaw's before and after behaviour.

### Flaw 1: A01:2021 — Broken Access Control

**Link:** [balanceView flaw](https://github.com/emaged/cyberBase/blob/fa5d454bba496be7f06b3b19bf39e6e66f0dea59/owasp/flaws/views.py#L67).

#### description of flaw 1

The balance view checks that a user is logged in, but retrieves an account using only the supplied `id`. It does not check ownership. A logged-in user can therefore view another user's balance by changing the URL.

#### how to fix it

Comment out line 68 and Uncomment the following code:

**Link:** [fix link 1](https://github.com/emaged/cyberBase/blob/fa5d454bba496be7f06b3b19bf39e6e66f0dea59/owasp/flaws/views.py#L70)
**Link:** [fix link 2](https://github.com/emaged/cyberBase/blob/fa5d454bba496be7f06b3b19bf39e6e66f0dea59/owasp/flaws/views.py#L9)

The application now searches for an account with the supplied ID that belongs to the logged-in user. If none exists, it returns 404.

#### exploit

As an example I've provided a possible exploit in [idor.py](https://github.com/emaged/cyberBase/blob/main/owasp/exploits/idor.py)
The script will try to get access to another users account and check its account balance. If successful it prints the value, but when the fix is implemented the attempt fails and the script shows a 404 error message.

### Flaw 2: A02:2021 — Cryptographic Failures

**Link:** [PASSWORD_HASHERS](https://github.com/emaged/cyberBase/blob/fa5d454bba496be7f06b3b19bf39e6e66f0dea59/owasp/mysite/settings.py#L134)

#### description of flaw 2

Passwords are stored using Django's salted MD5 hasher. Although they are not stored as plaintext, MD5 is too fast for password storage, making offline guessing inexpensive if hashes are obtained.

#### how to fix it

Remove or comment out the custom `PASSWORD_HASHERS` assignment so Django uses its default hashers.
This changes password storage from salted MD5 to PBKDF2-SHA256, which deliberately makes password guessing more computationally expensive.

Changing the hasher doesn't update the existing database, so to change the test database one has to rerun the seed command to recreate the demo users with the default password hasher.

As a note, superuser accounts won't be rehashed by the seed script.

#### exploit

[password-hash demonstration](https://github.com/emaged/cyberBase/blob/main/owasp/exploits/passwordHash.py)
To show the difference in time for checking a password against a hash value, run this script with:

```zsh
python manage.py shell < exploits/passwordHash.py
```

before and after applying the fix. A screenshot of this test is also provided in the screenshot folder.

### Flaw 3: A03:2021 — Injection

**Link:** [addressBookView and its commented fix](https://github.com/emaged/cyberBase/blob/fa5d454bba496be7f06b3b19bf39e6e66f0dea59/owasp/flaws/views.py#L95)

#### description of flaw 3

Classic example of SQL injection. Because user input is used directly in the string executed by `cursor.execute()` it is vulnerable to injection attacks.

#### how to fix it

Comment out the entire with `connection.cursor()` block, including `cursor.execute()` and `cursor.fetchall()`, then uncomment the ORM query.

Fixing can be done in many different ways. In this instance, the Django ORM is used with the logged in user's `request.user`, which prevents injection:

```python
address_book = Account.objects.exclude(user_id=request.user.id)
```

Another way to protect against injections like this would be to use parameter's for user supplied information, for example:

```python
cursor.execute(
    'SELECT username FROM auth_user WHERE id != %s',
    [account_id],
)
```

#### exploit

An example exploit is provided in [injection.py](https://github.com/emaged/cyberBase/blob/main/owasp/exploits/injection.py)
In the before-and-after screenshots for this flaw, the address book URL’s id parameter is set to the following SQL injection payload:

```sql
2" UNION SELECT password FROM auth_user WHERE id != "0
```

Before the fix, the injected UNION query causes stored password hashes to appear alongside usernames. After the fix, the ORM query uses the logged-in user’s ID instead of the supplied parameter, so the payload no longer affects the query and no password hashes are displayed.

### Flaw 4: A07:2021 — Identification and Authentication Failures

**Link:** [registerView and its commented validation](https://github.com/emaged/cyberBase/blob/fa5d454bba496be7f06b3b19bf39e6e66f0dea59/owasp/flaws/views.py#L21).

#### description of flaw 4

Registering a user is implemented without checking for password strength. This allows for a variety of unsafe password that are easy to guess.

for example:

- Before fix: register an unused username with 12345; registration succeeds.
- After fix: use another unused username with the same password; registration is rejected and an error appears in the terminal

#### how to fix it

The fix is to implement Django's password validation.
Uncomment the try except block at: [fix 4](https://github.com/emaged/cyberBase/blob/fa5d454bba496be7f06b3b19bf39e6e66f0dea59/owasp/flaws/views.py#L30)
also uncomment the necessary imports at [imports](https://github.com/emaged/cyberBase/blob/fa5d454bba496be7f06b3b19bf39e6e66f0dea59/owasp/flaws/views.py#L12)
The password validators can be customized in the`AUTH_PASSWORD_VALIDATORS` setting in mysite's `settings.py`. The default validators have been used here.
For validation use `validate_password(password, user=User(username=username))`
A temporary user is supplied in the second parameter, as the user hasn't been created yet.
An error is sent out to the console when validation fails.

### Flaw 5: A09:2021 — Security Logging and Monitoring Failures

**Link:** [disabled receiver registration](https://github.com/emaged/cyberBase/blob/fa5d454bba496be7f06b3b19bf39e6e66f0dea59/owasp/flaws/apps.py#L8), [authentication receivers](https://github.com/emaged/cyberBase/blob/main/owasp/flaws/signals.py), and [disabled logging configuration](https://github.com/emaged/cyberBase/blob/fa5d454bba496be7f06b3b19bf39e6e66f0dea59/owasp/mysite/settings.py#L141).

#### description of flaw 5

By default logging is not enabled for logging in and out. This exposes certain vulnerabilities, as for example brute force attacks can go unnoticed. Request log may appear, but authentication logs have to be implemented manually.

#### how to fix it

Use Django's signals to set up logging for authentication.
The `signals.py` file sets which signals are handled, and how the are handled.
The main fix here is to enable the signals by uncommenting [disabled receiver registration](https://github.com/emaged/cyberBase/blob/fa5d454bba496be7f06b3b19bf39e6e66f0dea59/owasp/flaws/apps.py#L8), and uncommenting the [disabled logging configuration](https://github.com/emaged/cyberBase/blob/fa5d454bba496be7f06b3b19bf39e6e66f0dea59/owasp/mysite/settings.py#L141) to enable proper formatting and showing INFO level logs.

After the fix, the terminal will show timestamped WARNING records for failed logins and INFO records for successful logins and logouts.
