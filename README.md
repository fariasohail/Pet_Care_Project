# 🐾 Pet Care Jikimee

A small, cute website for looking after pets. It is made with **Python (Flask)**, **HTML** and **CSS** only.

It has 3 modules:
1. **My Pets (user input / output):** add pets and see them as cards.
2. **Schedule:** plan feeding, walks, baths, medicine and vet visits, and mark each one as done.
3. **Cost:** save what you spend on each pet and see totals by category and by pet.

---

## ▶️ How to run it

**Step 1: Install Python.** Download it from https://www.python.org/downloads/
*(On Windows, tick the box **"Add Python to PATH"** during installation.)*

**Step 2: Open a terminal inside this folder.**
- Windows: open the `pet-care-jikimee` folder, click the address bar, type `cmd` and press Enter.
- Mac: open Terminal, type `cd ` (with a space), drag the folder into the window and press Enter.

**Step 3: Install Flask** (you only need to do this once):
```
pip install flask
```
(On Mac, use `pip3` instead of `pip`.)

**Step 4: Start the website:**
```
python app.py
```
(On Mac, use `python3 app.py`.)

**Step 5:** Open your browser and go to **http://127.0.0.1:5000**

To stop the website, press `Ctrl + C` in the terminal.

---

## 📁 Files

```
pet-care-jikimee/
├── app.py              ← Python: all the logic and the database
├── requirements.txt    ← list of libraries needed (only Flask)
├── petcare.db          ← database file (created automatically on the first run)
├── static/
│   └── style.css       ← CSS: the cute pastel theme
└── templates/          ← HTML pages
    ├── base.html       ← shared header, menu and footer
    ├── index.html      ← home page (summary)
    ├── pets.html       ← Module 1
    ├── schedule.html   ← Module 2
    └── cost.html       ← Module 3
```

---

## 🎤 Viva guide: how we made it

### What technologies did we use?
| Technology | What it does |
|---|---|
| **Python** | The "brain" (backend). It receives form data, saves it and sends pages back. |
| **Flask** | A small Python library (framework) for making websites. It connects URLs to Python functions. |
| **SQLite** | A database that comes built into Python (`import sqlite3`). Our data is stored in the file `petcare.db`. |
| **HTML** | The structure of the pages: forms, tables, buttons. |
| **Jinja** | Flask's template language: `{{ }}` and `{% %}` inside the HTML, used to show data from Python. |
| **CSS** | The look: pastel colours, rounded cards, polka dots and hover effects. |

### How does the website work? (request → response)
1. The user opens a page, for example `/pets`. The browser sends a **GET** request.
2. Flask finds the matching function (`@app.route("/pets")`) and runs it.
3. The function reads data from the database and calls `render_template("pets.html", pets=...)`.
4. Jinja fills the HTML with that data, and the browser shows the page.
5. When the user fills in a form and clicks the button, the browser sends a **POST** request with the form data.
6. Python reads the data with `request.form["name"]`, saves it with an `INSERT` SQL command, then **redirects** back to the page so the new data shows up.

### The database: 3 tables, one for each module
- `pets` (id, name, kind, age, owner)
- `schedule` (id, pet_id, task, day, time, done)
- `costs` (id, pet_id, item, category, amount, day)

`pet_id` links a task or a cost to a pet. We use **JOIN** in SQL to show the pet's name next to each task or cost.

### Module 1: My Pets (Input / Output)
- **Input:** an HTML `<form method="POST">` with name, type, age and owner.
- **Output:** the saved pets are shown as cards, using a `{% for p in pets %}` loop.
- **Delete:** removes the pet, and also removes its tasks and costs so no data is left over.

### Module 2: Schedule
- Pick a pet, a task (Feeding, Walk, Bath...), a date and a time.
- Tasks are sorted with `ORDER BY done, day, time`, so unfinished and earliest tasks come first.
- **Done ✓** switches the task with `done = 1 - done` (0 becomes 1, 1 becomes 0). Done tasks get a line through them (CSS `text-decoration: line-through`).
- The home page shows the next 3 tasks that are not done yet.

### Module 3: Cost
- Pick a pet, item, category, amount and date.
- Python checks that the amount is a valid number and not negative (`try / except ValueError`).
- Totals are worked out with SQL `SUM()` and `GROUP BY`:
  - **by category** (Food, Vet, Toys...)
  - **by pet**
  - **overall total**

### The theme (CSS)
- Colours are saved once as **CSS variables** (`--pink`, `--mint`, `--peach`, `--lilac`) and reused everywhere.
- Polka-dot background made with `radial-gradient`.
- Rounded corners (`border-radius`), a soft shadow under the cards, and a dashed header border.
- **Flexbox** and **Grid** make the layout fit any screen size.
- Buttons grow slightly when you hover over them (`transform: scale(1.05)`).

### Possible viva questions
- **Why Flask?** It is small and simple, and easy to learn for a project of this size.
- **Why SQLite?** It needs no installation, it is built into Python, and it saves data in a single file.
- **What is `?` in the SQL?** A placeholder. It inserts user data safely and prevents **SQL injection**.
- **What is `flash()`?** It shows a one-time message, such as "Expense saved!".
- **What is `base.html`?** A parent template. The other pages use `{% extends "base.html" %}`, so the header and menu are written only once.
- **Why redirect after POST?** So the form is not sent a second time when the page is refreshed.
- **What does `required` do in the form?** The browser will not submit the form if that field is empty.
