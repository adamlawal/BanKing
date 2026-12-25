# BanKing

A desktop banking simulator built with Python and Tkinter. Sign up, log in, check a balance and send money to another user. It is a learning project and holds no real money.

## Run it

```sh
git clone https://github.com/adamlawal/BanKing
cd BanKing
pip install -r requirements.txt
cd "tkinter stuff"
python page.py
```

Tkinter ships with most Python installs. On Ubuntu, run `sudo apt install python3-tk` first.

## How it works

- `page.py` holds the windows.
- `bank.py` holds accounts, sign-in and transfers.
- Data is saved in `user_db.csv` and `transaction_db.csv` on your machine. Git ignores both.
- Passwords are stored as salted scrypt hashes.

## Test it

```sh
pip install pytest
pytest "tkinter stuff"
```
