
import pandas as pd
df = pd.read_csv("dirty_customers.csv")
# Исправление возраста

age = pd.to_numeric(df["age"].str.strip(), errors="coerce")
valid = age.ge(0) & age.lt(150) & age.mod(1).eq(0)
df["age"] = age.where(valid).astype("Int64")

# Исправление количества в заказе
amount = pd.to_numeric(df["order_amount"], errors="coerce")
valid_amount = (amount >= 0) & (amount < 1_000)
df["order_amount"] = amount.where(valid_amount)
# Исправление статуса заказа
df["account_status"] = df["account_status"].str.strip().str.capitalize()
# Приведение названия стран к единому виду
country = df["country"].str.strip()
key = country.str.upper().str.replace(".", "", regex=False)
df["country"] = country.mask(key.isin(["USA", "UNITED STATES"]), "USA")
df["country"] = df["country"].mask(key.isin(["UK", "UNITED KINGDOM"]), "UK")
# Удаление пустого столбца
df = df.drop(columns=['unused_flag'])
# Удаление дупликатов
df = df.drop_duplicates(subset="customer_id", keep="first")
# Исправление даты
dates = df["signup_date"].astype("string").str.strip()
parsed = pd.to_datetime(dates, format="%Y-%m-%d", errors="coerce")
for fmt in ["%d-%m-%Y", "%m/%d/%Y", "%B %d, %Y"]:
    parsed = parsed.fillna(pd.to_datetime(dates, format=fmt, errors="coerce"))
df["signup_date"] = parsed.dt.strftime("%Y-%m-%d")
# Исправление имен
df["full_name"] = df["full_name"].str.strip().str.replace(r'\s+', ' ', regex=True).str.title()

names = df["full_name"].unique()
corrections = {}

for name in names:
    for other in names:
        if other.startswith(name) and len(other) == len(name) + 1:
            corrections[name] = other

df["full_name"] = df["full_name"].replace(corrections)
# Email исправление
email = df["email"].str.strip()
valid_email = email.str.fullmatch(
    r"[\w.+-]+@[\w-]+(?:\.[\w-]+)*\.[a-zA-Z]{2,}",
    na=False
)
df["email"] = email.where(valid_email)
# Исправление заметок
notes = df["notes"].astype("string").str.strip()

# Исправление ошибок кодировки
notes = notes.str.replace("ReciÃ©ved", "Received", regex=False)
notes = notes.str.replace("\x00", "", regex=False)

# Поиск некорректных символов и бессмысленных записей
invalid_notes = notes.str.contains(r"�|lorem ipsum", case=False, na=False)
invalid_notes = invalid_notes | notes.str.lower().isin(["test", "sample", ""])

# Замена некорректных записей пропусками
df["notes"] = notes.mask(invalid_notes)
#Запись в файл csv
df.to_csv("clean_customers.csv", index=False, encoding="utf-8-sig")

