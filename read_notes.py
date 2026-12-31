import csv  # to write the CSV file
allergy_yes = 0
allergy_no = 0
allergy_unknown = 0
smokers = 0 # creates the variable and starts it at 0
former_smokers = 0
non_smokers = 0
smoking_unknown = 0
total_age = 0  
patients = 0
# Open my notes file to read it. # encoding="utf-8" keeps accents and special letters (años, ü) correct. # "as f" gives the open file a short nickname: f
#"w" means write mode: Python creates the file, or overwrites it each time you run the program.
#newline="" stops empty lines appearing between rows (a classic CSV annoyance).
#writer.writerow([...]) writes one row.
with open("notes_patients_251203.txt", encoding="utf-8") as f, open("patients_table.csv", "w", newline="", encoding="utf-8") as out:
    writer = csv.writer(out)
    writer.writerow(["patient", "age", "sex", "smoker", "allergy", "allergen"])
  # Go through the file one line at a time (= one patient at a time).
    # "line" holds the text of the current line.
    # enumerate counts the lines for me and stores the count in "number".
    # start=1 makes it count from 1 instead of 0.
    for number, line in enumerate(f, start=1):
        note = line.strip().lower() # remove line break, make everything lowercase
         # Age: the text before "-year-old", turned into a number
        age = int(note.split("-year-old")[0])

        # Sex: check "woman" FIRST, because "woman" contains "man"
        if "woman" in note:
            sex = "F"
        elif "man" in note:
            sex = "M"
        else:
            sex = "?"
        if "non-smoker" in note: # check this FIRST,"non-smoker" contains "smoker"
            smoker = "no"
            non_smokers = non_smokers + 1      # add 1 to this counter
        elif "former smoker" in note: # also contains "smoker",it goes before the plain check
            smoker = "former"
            former_smokers = former_smokers + 1
        elif "smoker" in note:
            smoker = "yes"
            smokers = smokers + 1
        else:
            smoker = "unknown"
            smoking_unknown = smoking_unknown + 1
        # Allergies: check "denies" FIRST (negation!)
        if "denies allergies" in note:
            allergy = "no"
            allergen = ""
            allergy_no = allergy_no + 1
        elif "allergy to" in note:
            allergy = "yes"
            # take the text after "allergy to ", up to the next full stop
            allergen = note.split("allergy to ")[1].split(".")[0]
            allergy_yes = allergy_yes + 1
        elif "allergy" in note:
            allergy = "yes"
            # take the word just before " allergy"
            allergen = note.split(" allergy")[0].split(". ")[-1]
            allergy_yes = allergy_yes + 1
        else:
            allergy = "unknown"
            allergen = ""
            allergy_unknown = allergy_unknown + 1

        total_age = total_age + age
        patients = patients + 1
        print(number, age, sex, smoker, allergy, allergen)
        writer.writerow([number, age, sex, smoker, allergy, allergen])
    
# AFTER the loop (not indented): show the totals
print()
print("Smokers:", smokers)
print("Former smokers:", former_smokers)
print("Non-smokers:", non_smokers)
print("Unknown:", smoking_unknown)
print("Allergy yes:", allergy_yes)
print("Allergy no:", allergy_no)
print("Allergy unknown:", allergy_unknown)
print("Total patients:", patients)
print("Average age:", round(total_age / patients, 1))