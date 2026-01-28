import sqlite3 #database
import os # handle file paths
import shutil #copy receipt images
import matplotlib.pyplot as plt # create charts
from datetime import datetime# current date

# Database setup
conn = sqlite3.connect("expenses.db")
cursor = conn.cursor()
#create table if doesn't exists
cursor.execute("""
CREATE TABLE IF NOT EXISTS expenses (
    id INTEGER PRIMARY KEY,
    date TEXT,
    category TEXT,
    amount REAL,
    description TEXT,
    image_path TEXT
)
""")
conn.commit()
# to add table for advance level 
'''
try:
    cursor.execute("ALTER TABLE expenses ADD COLUMN image_path TEXT")
    conn.commit()
except:
    pass
'''
#define a function for daily expenses
def add_expense():
    # 1. date
    date = input("Enter date (YYYY-MM-DD) or press Enter for today: ")
    if date == "":
        # datetime is a module, now() is a function fo rcurrent d&t, strftime() is a formatting function 
        date = datetime.now().strftime("%Y-%m-%d")
    #2. category, amount, description
    category = input("Enter category: ")
    amount = float(input("Enter amount: "))
    description = input("Enter description: ")
    #3. Receipt image
    image_path=input("enter receipt image path (or press enter to skip):")
    
    #4. copy image into receipts folder
    #Only continue if the user typed something AND the file exists.
    if image_path !="" and os.path.exists(image_path):
        #os.path.basename() is to extract just the file name
        filename=os.path.basename(image_path)
       # to combine folder and filename. It is a destination path
        new_path=os.path.join("receipts",filename)
       #this copies the file from source to destination 
        shutil.copy(image_path,new_path)
    else:
        # no receipt image for this expense
        new_path=None
    #5. insert into database
    cursor.execute(
        "INSERT INTO expenses (date, category, amount, description,image_path) VALUES (?, ?, ?, ?, ?)",
        (date, category, amount, description,new_path)
    )
    conn.commit()
    print("Expense added successfully!")
    if new_path:
        print(f"Receipt saved at: {new_path}")

#define a function for monthly report 
def monthly_report():
    month = input("Enter month (YYYY-MM): ")

    cursor.execute("""
    SELECT category, SUM(amount) 
    FROM expenses
    WHERE date LIKE ? 
    GROUP BY category
    """, (month + "%",))# % means any date of that month and ? is replaced by month+%

    results = cursor.fetchall()# for all the rows returned by SQL
    
    if not results:
        print ("No expenses found for this month.")
        return
    
    print("\nMonthly Expense Report")
    print("----------------------")

    total = 0
    for category, amount in results:
        print(category, ":", amount)
        total += amount #grand total of all expenses in that month

    print("----------------------")
    print("Total:", total)
# define a function for pie chart
def expense_chart():
    month=input("enter month(yyyy-mm):")

    cursor.execute("""
                SELECT category, SUM(amount)
                   FROM expenses
                   WHERE date Like ?
                   GROUP BY category 
                   """, (month + "%",))
    data=cursor.fetchall()

    if not data:
        print("No data found for this month")
        return
    
    categories=[row[0] for row in data]#row[0]-first element of each tuple(the category name)and row in data-create a list of categories
    amounts=[row[1] for row in data]# row[2]-second element of each tuple

    plt.figure()#creates a new figure/window for the chart
    plt.pie(amounts,labels=categories, autopct='%1.1f%%')# sizes of slixes, label for each slice and percentage of eaxh slice on the chart respectively. %1.1f%% means eg.10.1%
    plt.title(f"Expense Distribution -{month}")#title for the chart
    plt.show()#displays the chart in a new window
#define a function for yearly report 
def yearly_report():
    year=input("Enter year (yyyy):")

    cursor.execute("""
                SELECT category, SUM(amount)
                FROM expenses
                WHERE date LIKE?
                GROUP BY category 
                   """, (year+ "%",))
    results=cursor.fetchall()

    print(f"\n Yearly Report for {year} ")
    print("-----------------------------")
    total=0
    for category, amount in results:
        print(category,":", amount)
        total+=amount
    
    print("---------------------------")
    print("Total Yearly Expense:",total)

# Main menu
while True:
    print("\nPersonal Expense Tracker")
    print("1. Add Expense (with image)")
    print("2. View Monthly Report")
    print("3. Expense chart(pie)")
    print("4. Yearly report")
    print("5. Exit")

    choice = input("Choose an option: ")

    if choice == "1":
        add_expense()
    elif choice == "2":
        monthly_report()
    elif choice=="3":
        expense_chart()
    elif choice=="4":
         yearly_report()
    elif choice == "5":
        print("Goodbye!")
        break
    else:
        print("Invalid choice")