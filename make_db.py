import csv
import sqlite3

# Create (or open) the database file
conn = sqlite3.connect("patients.db")
cur = conn.cursor()

# Create the table (delete the old one first, so re-running is safe)
cur.execute("DROP TABLE IF EXISTS patients")
cur.execute("CREATE TABLE patients (patient INTEGER, age INTEGER, sex TEXT, smoker TEXT, allergy TEXT, allergen TEXT)")

# Copy every row from your CSV into the table
with open("patients_table.csv", encoding="utf-8") as f:
    reader = csv.reader(f)
    next(reader)  # skip the header row
    for row in reader:
        cur.execute("INSERT INTO patients VALUES (?, ?, ?, ?, ?, ?)", row)
conn.commit()  # save the changes
def show(title, query): #define a function
    print()                      # empty line between answers
    print("== " + title + " ==")
    for row in cur.execute(query):
        print("  ", *row)        # the * prints the values without brackets and quotes

# Question 1: which smokers have an allergy?
# Question 2: how many patients of each sex, and their average age?
# Question 3: which allergens appear, and how often?
# Question 4: how many patients in each smoking group?
# Question 5: average age in each smoking group
# Question 6: patients over 50, oldest first
# Question 7: youngest and oldest patient
# Question 8: smoking status by sex
# Question 9: what percentage of patients has an allergy?
# Question 10: patients by age group
show("1. Smokers with allergies (patient, age, allergen)",
     "SELECT patient, age, allergen FROM patients WHERE smoker = 'yes' AND allergy = 'yes'")
show("2. Patients and average age by sex",
     "SELECT sex, COUNT(*), ROUND(AVG(age), 1) FROM patients GROUP BY sex")
show("3. Allergens",
     "SELECT allergen, COUNT(*) FROM patients WHERE allergy = 'yes' GROUP BY allergen ORDER BY COUNT(*) DESC")
show("4. Smoking groups",
     "SELECT smoker, COUNT(*) FROM patients GROUP BY smoker")
show("5. Average age by smoking",
     "SELECT smoker, ROUND(AVG(age), 1) FROM patients GROUP BY smoker")
show("6. Patients over 50 (patient, age, sex)",
     "SELECT patient, age, sex FROM patients WHERE age > 50 ORDER BY age DESC")
show("7. Youngest and oldest",
     "SELECT MIN(age), MAX(age) FROM patients")
show("8. Smoking by sex",
     "SELECT sex, smoker, COUNT(*) FROM patients GROUP BY sex, smoker")
show("9. Patients with an allergy (%)",
     "SELECT ROUND(100.0 * SUM(allergy = 'yes') / COUNT(*), 1) FROM patients")
show("10. Age groups",
     "SELECT CASE WHEN age < 30 THEN '18-29' WHEN age < 50 THEN '30-49' ELSE '50+' END AS age_group, COUNT(*) FROM patients GROUP BY age_group")

conn.close()