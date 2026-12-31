import json
import sqlite3

conn = sqlite3.connect("patients.db")
cur = conn.cursor()

# Smoking status by sex: one list of counts per sex, in the order yes / former / no
groups = ["yes", "former", "no"]
women = [cur.execute("SELECT COUNT(*) FROM patients WHERE sex = 'F' AND smoker = ?", (g,)).fetchone()[0] for g in groups]
men = [cur.execute("SELECT COUNT(*) FROM patients WHERE sex = 'M' AND smoker = ?", (g,)).fetchone()[0] for g in groups]

# Allergy status: yes / no / unknown
allergy_groups = ["yes", "no", "unknown"]
allergy = [cur.execute("SELECT COUNT(*) FROM patients WHERE allergy = ?", (g,)).fetchone()[0] for g in allergy_groups]

# Allergens: which ones, and how many patients each
allergens = cur.execute("SELECT allergen, COUNT(*) FROM patients WHERE allergy = 'yes' GROUP BY allergen ORDER BY COUNT(*) DESC").fetchall() #gives list of rows
allergen_names = [row[0] for row in allergens] #split into names & numbers
allergen_counts = [row[1] for row in allergens]

# Average age by smoking status, in the order yes / former / no
avg_age_smoking = [cur.execute("SELECT ROUND(AVG(age), 1) FROM patients WHERE smoker = ?", (g,)).fetchone()[0] for g in groups]

# Age groups: how many patients in each band
age_rows = cur.execute("SELECT CASE WHEN age < 30 THEN '18-29' WHEN age < 50 THEN '30-49' ELSE '50+' END AS age_group, COUNT(*) FROM patients GROUP BY age_group").fetchall() #CASE WHEN if/elif/else inside SQL and GROUP BY counts them. Gives list of rows.
age_labels = [row[0] for row in age_rows]
age_counts = [row[1] for row in age_rows]

# Patients and average age by sex
sex_rows = cur.execute("SELECT sex, COUNT(*), ROUND(AVG(age), 1) FROM patients GROUP BY sex").fetchall()
sex_names = {"F": "Women", "M": "Men"} 
sex_labels = [f"{sex_names[row[0]]} (n = {row[1]})" for row in sex_rows]
sex_avg_age = [row[2] for row in sex_rows] #the third value, the average age

# Key numbers for the cards
total, avg_age, min_age, max_age = cur.execute("SELECT COUNT(*), ROUND(AVG(age), 1), MIN(age), MAX(age) FROM patients").fetchone()
allergy_pct = cur.execute("SELECT ROUND(100.0 * SUM(allergy = 'yes') / COUNT(*), 1) FROM patients").fetchone()[0]

# Lists of patients for the two tables
smoker_allergy = cur.execute("SELECT patient, age, allergen FROM patients WHERE smoker = 'yes' AND allergy = 'yes'").fetchall()
over_50 = cur.execute("SELECT patient, age, sex FROM patients WHERE age > 50 ORDER BY age DESC").fetchall()

conn.close()

def table_rows(rows):
    html_rows = ""                           # start with empty text
    for row in rows:                         # one patient at a time
        cells = ""
        for value in row:                    # one value at a time
            cells += f"<td>{value}</td>"     # wrap it in a table cell
        html_rows += f"<tr>{cells}</tr>"     # wrap the cells in a row
    return html_rows                         # give back the finished text

html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Clinical notes: results</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@700&family=Public+Sans:wght@400&display=swap">
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.min.js"></script>
<style>
  body {{ background:#FAF6EE; color:#2F2A24; font-family:"Public Sans", sans-serif; margin:40px; }}
  h1 {{ font-family:"Space Grotesk", sans-serif; }}
  .chart {{ max-width:640px; margin-bottom:48px; }}
  .note {{ color:#6B6257; font-size:14px; }}
    .cards {{ display:flex; gap:16px; flex-wrap:wrap; margin-bottom:40px; }}
  .card {{ background:#FFFFFF; border:1px solid #E4DCCD; border-radius:12px; padding:16px 20px; min-width:140px; }}
  .num {{ font-family:"Space Grotesk", sans-serif; font-size:30px; color:#8C5226; }}
  .lbl {{ color:#6B6257; font-size:13px; }}
    h2 {{ font-family:"Space Grotesk", sans-serif; font-size:18px; margin-top:8px; }}
  table {{ border-collapse:collapse; margin-bottom:40px; background:#FFFFFF; }}
  th, td {{ border:1px solid #E4DCCD; padding:6px 14px; text-align:left; }}
  th {{ background:#F4E0CC; }}
</style>
</head>
<body>
<h1>Clinical notes: results</h1>
<p class="note">21 synthetic clinical notes, extracted with Python. Data are made up.</p>
<div class="cards">
  <div class="card"><div class="num">{total}</div><div class="lbl">patients</div></div>
  <div class="card"><div class="num">{avg_age}</div><div class="lbl">average age (years)</div></div>
  <div class="card"><div class="num">{min_age} to {max_age}</div><div class="lbl">age range (years)</div></div>
  <div class="card"><div class="num">{allergy_pct}%</div><div class="lbl">with a known allergy</div></div>
</div>
<div class="chart"><canvas id="smoking"></canvas></div>
<div class="chart"><canvas id="allergy"></canvas></div>
<div class="chart"><canvas id="allergens"></canvas></div>
<div class="chart"><canvas id="age_smoking"></canvas></div>
<div class="chart"><canvas id="age_groups"></canvas></div>
<div class="chart"><canvas id="sex"></canvas></div>
<h2>Smokers with a known allergy</h2>
<table><tr><th>Patient</th><th>Age</th><th>Allergen</th></tr>{table_rows(smoker_allergy)}</table>
<h2>Patients over 50</h2>
<table><tr><th>Patient</th><th>Age</th><th>Sex</th></tr>{table_rows(over_50)}</table>
<script>
Chart.defaults.font.family = "Public Sans";
Chart.defaults.color = "#2F2A24";
new Chart(document.getElementById("smoking"), {{
  type: "bar",
  data: {{ labels: ["Smoker", "Former smoker", "Non-smoker"],
           datasets: [{{ label: "Women", data: {json.dumps(women)}, backgroundColor: "#C9A03D" }},
                      {{ label: "Men", data: {json.dumps(men)}, backgroundColor: "#1D5560" }}] }},
  options: {{ plugins: {{ title: {{ display: true, text: "Smoking status by sex" }} }} }}
}});
new Chart(document.getElementById("allergy"), {{
  type: "bar",
  data: {{ labels: ["Allergy", "No allergy", "Not recorded"],
           datasets: [{{ label: "Patients", data: {json.dumps(allergy)}, backgroundColor: ["#B87333", "#8FA889", "#E4DCCD"] }}] }},
  options: {{ plugins: {{ title: {{ display: true, text: "Allergy status" }}, legend: {{ display: false }} }} }}
}});

new Chart(document.getElementById("allergens"), {{
  type: "bar",
  data: {{ labels: {json.dumps(allergen_names)},
           datasets: [{{ label: "Patients", data: {json.dumps(allergen_counts)}, backgroundColor: "#B87333" }}] }},
  options: {{ indexAxis: "y", plugins: {{ title: {{ display: true, text: "Allergens" }}, legend: {{ display: false }} }} }}
}});
new Chart(document.getElementById("age_smoking"), {{
  type: "bar",
  data: {{ labels: ["Smoker", "Former smoker", "Non-smoker"],
           datasets: [{{ label: "Average age (years)", data: {json.dumps(avg_age_smoking)}, backgroundColor: "#8FA889" }}] }},
  options: {{ plugins: {{ title: {{ display: true, text: "Average age by smoking status" }}, legend: {{ display: false }} }} }}
}});
new Chart(document.getElementById("age_groups"), {{
  type: "bar",
  data: {{ labels: {json.dumps(age_labels)},
           datasets: [{{ label: "Patients", data: {json.dumps(age_counts)}, backgroundColor: "#1D5560" }}] }},
  options: {{ plugins: {{ title: {{ display: true, text: "Patients by age group" }}, legend: {{ display: false }} }} }}
}});
new Chart(document.getElementById("sex"), {{
  type: "bar",
  data: {{ labels: {json.dumps(sex_labels)},
           datasets: [{{ label: "Average age (years)", data: {json.dumps(sex_avg_age)}, backgroundColor: ["#C9A03D", "#1D5560"] }}] }},
  options: {{ plugins: {{ title: {{ display: true, text: "Average age by sex" }}, legend: {{ display: false }} }} }}
}});

</script>
</body>
</html>"""

with open("chart.html", "w", encoding="utf-8") as out:
    out.write(html)
print("chart.html created! Open it with: open chart.html")