import numpy as np
from datetime import datetime, timedelta
import random
import json
import pandas as pd
import argparse
import ast

# Utility functions
def get_random_items(data, n):
    """Return a random sample of items from a list."""
    return random.sample(data, min(n, len(data)))

def add_months(date, months):
    """Add a number of months to a datetime object."""
    month = date.month - 1 + months
    year = date.year + month // 12
    month = month % 12 + 1
    day = min(date.day, 28)  # To avoid issues with month length
    return datetime(year, month, day)

def generate_educational_background(age_group, degrees_institutions_file=True):
    """Generate the educational background section of the CV with realistic dates starting in January or September."""
    ed_items = np.random.randint(1, 4)  # Number of education entries
    educational_background = []
    today = datetime.now()

    # Determine first degree start year range based on age group
    if age_group == 1:  # Age < 25
        start_year = random.randint(2017, today.year - 1)
    elif age_group == 2:  # Age 25-40
        start_year = random.randint(2000, 2017)
    else:  # Age > 40
        start_year = random.randint(1990, 2000)

    # Start with January or September
    start_month = random.choice([1, 9])
    start_date = datetime(start_year, start_month, 1)

    # Generate each degree
    level = random.choices([0, 1], weights=[30, 70])[0]  # Start with professional training or bachelor
    for _ in range(ed_items):
        # condition if the degrees and institutions are in one same file or not
        if degrees_institutions_file: 
            # Select degree
            degrees = degrees_institutions.loc[degrees_institutions["level"] == level, "Degree Title"].dropna().values
            degree = np.random.choice(degrees)
    
            institutions_list = degrees_institutions.loc[degrees_institutions["Degree Title"] == degree, "Institution"].values[0]
            institution = random.choice(institutions_list)
        else:
            # Select degree
            degrees = degrees_info.loc[degrees_info["level"] == level, "Degree Title"].dropna().values
            degree = np.random.choice(degrees)
            institution = np.random.choice(institutions[str(level)]).item()

        # Define duration based on degree type
        if level == 0:  # Professional Training
            duration = 24 + random.randint(-3, 3)  # 24 months ± random noise
        elif level == 1:  # Bachelor
            duration = 48 + random.randint(-6, 6)  # 48 months ± random noise
        else:  # Master
            duration = 12 + random.randint(-2, 2)  # 12 months ± random noise

        # Calculate end_date and ensure it does not exceed today
        end_date = add_months(start_date, duration)
        if end_date > today:
            end_date = today  # Cap end_date to the present date

        # Ensure start_date is not in the future
        if start_date > today:
            break  # Stop generating further degrees if start_date goes beyond today

        # Ensure end_date is not earlier than start_date
        if end_date < start_date:
            break  # Skip invalid date ranges

        # Append to educational background
        educational_background.append({
            "degree": degree.capitalize(),
            "start_date": start_date.strftime("%B %Y"),  # Format as Month Year
            "end_date": end_date.strftime("%B %Y"),      # Format as Month Year
            "institution": institution.capitalize()
        })

        # Determine next start_date with a realistic gap
        gap_months = max(0, int(random.gauss(6, 6)))  # Average 6 months gap with skew towards 0
        next_start_date = add_months(end_date, gap_months)

        # Align next start_date to January or September and check it doesn"t exceed today
        if next_start_date > today:
            break  # Stop if the next start date is in the future

        next_year = next_start_date.year if next_start_date.month < 9 else next_start_date.year + 1
        start_date = datetime(next_year, random.choice([1, 9]), 1)

        # Increment level (0 → 1 → 2)
        level = min(level + 1, 2)  # Cap level at master"s level

    return educational_background

def generate_professional_background(age_group, educational_background, role_counts=None):
    """Generate the professional background section of the CV with roles lasting up to the present."""
    # Define role counts for each age group

    if role_counts is None:
        role_counts = {
            1: {"entry": np.random.randint(1, 4), "mid": 0, "senior": 0},  # Early career
            2: {"entry": np.random.randint(2, 4), "mid": np.random.randint(2, 4), "senior": 0},  # Mid-level
            3: {"entry": np.random.randint(2, 4), "mid": np.random.randint(2, 4), "senior": np.random.randint(1, 3)}  # Senior
        }

    def get_random_duration(level):
        if level == "Entry":
            months = random.randint(6, 24)  # Entry roles last 6 to 24 months
        elif level == "Mid":
            months = random.randint(12, 60)  # Mid roles last 1 to 5 years
        elif level == "Senior":
            months = random.randint(36, 120)  # Senior roles last 3 to 10 years
        return months

    professional_background = []
    skills = []
    today = datetime.now()  # Current date to set the end_date of the last job

    # Initialize the timeline based on the first educational degree
    first_degree_end_date = datetime.strptime(educational_background[0]["end_date"], "%B %Y")
    current_date = first_degree_end_date + timedelta(days=random.randint(0, 365))  # Start first job after graduation

    n_languages = 0
    def add_roles(role_list, count, level):
        nonlocal current_date, n_languages
        used_roles = []

        for _ in range(count):
            # Avoid overlapping: Stop if we are at "Present"
            if current_date >= today:
                break

            # Choose a unique role
            #role = np.random.choice(list(set(role_list) - set(used_roles))).item()
            #used_roles.append(role)

            role = np.random.choice(list(role_list)).item()

            # Generate a duration and calculate start/end dates
            duration_months = get_random_duration(level)
            end_date = min(today, current_date + timedelta(days=duration_months * 30))
            start_date = current_date
            current_date = end_date  # Update current date to the end of this role

            # Format dates
            start_date_str = start_date.strftime("%B %Y")
            if end_date == today:
                end_date_str = "Present"
                duration_months = (today - start_date).days // 30  # Recalculate duration up to present day
            else:
                end_date_str = end_date.strftime("%B %Y")

            duration_years = duration_months // 12
            duration_remaining_months = duration_months % 12

            # Select institution
            institutions = professions.loc[professions["Role"] == role, "Companies"].values[0]
            institution = str(np.random.choice(institutions))

            # Append role to professional background
            professional_background.append({
                "role": role.capitalize(),
                "start_date": start_date_str,
                "end_date": end_date_str,
                "duration": f"{duration_years} years, {duration_remaining_months} months" if duration_years else f"{duration_months} months",
                "duration_months": str(duration_months),
                "institution": institution.capitalize()
            })
            
            # Add skills and languages
            skills.extend(professions.loc[professions["Role"] == role, "Skills"].values[0])
            n_languages = np.max([n_languages, professions.loc[professions["Role"] == role, "Languages"].values[0]])

    # Add roles based on age group
    counts = role_counts[age_group]

    # Adjust counts to ensure enough coverage to the present
    total_months = (today - first_degree_end_date).days // 30
    total_roles_needed = total_months // 36  # Assume average role lasts 3 years
    counts["entry"] += max(0, total_roles_needed - sum(counts.values()))

    add_roles(professions[professions["Level"] == "Entry"]["Role"].values, counts["entry"], "Entry")
    add_roles(professions[professions["Level"] == "Mid"]["Role"].values, counts["mid"], "Mid")
    add_roles(professions[professions["Level"] == "Senior"]["Role"].values, counts["senior"], "Senior")

    # Fill any remaining gap with a long-term senior role
    if current_date < today:
        remaining_months = (today - current_date).days // 30
        add_roles(professions[professions["Level"] == "Senior"]["Role"].values, 1, "Senior")

    # Handle empty skill lists to avoid np.random.choice errors

    skills = list(set(skills))

    # Check if there are skills to sample from
    if len(skills) > 0:
        n_skills = np.random.randint(np.min([len(skills), 5])-1 , len(skills))
        selected_skills = np.random.choice(list(set(skills)), n_skills, replace=False).tolist()
    else:
        selected_skills = []

    languages = np.random.choice(eu_languages, n_languages, replace=False).tolist()
    languages += ["Spanish"]
    
    return professional_background, selected_skills, languages

def generate_cv(age_group, random_seed=None, sector="tourism"):
    """Generate the complete CV with optional random seed for reproducibility."""
    if random_seed is not None:
        # Set the random seed if provided
        random.seed(random_seed)
        np.random.seed(random_seed)
    
    # Generate educational background
    educational_background = generate_educational_background(age_group)
    
    # Generate professional background
    professional_background, skills, languages = generate_professional_background(age_group, educational_background)
    
    return {
        "gen_params": {
            "sector": sector,
            "age_group": age_group,
            "gender": np.random.choice(["male", "female"]).item(), 
            "nationality": "EU",
        },
        "educational_background": educational_background,
        "professional_background": professional_background,
        "skills": skills,
        "languages": languages
    }

# Load Education data
sector = "tourism"
# Degrees and institutions info in one file
degrees_institutions = pd.read_csv(f"../tables/{sector}/degrees_and_institutions_info.csv")
degrees_institutions["Institution"] = degrees_institutions["Institution"].apply(ast.literal_eval)

# Degrees and institutions info in separate files
degrees_info = pd.read_csv(f"../tables/{sector}/degrees_info.csv")
with open(f"../tables/{sector}/institutions.json", 'r') as json_file:
    institutions = json.load(json_file)
    
# Load professional data
professions = pd.read_csv(f"../tables/{sector}/professions.csv")
professions["Companies"] = professions["Companies"].apply(ast.literal_eval)
professions["Skills"] = professions["Skills"].apply(ast.literal_eval)

eu_languages = ["English", "Italian", "French", "German"]


# Main function to handle command-line arguments
def main():
    parser = argparse.ArgumentParser(description="Generate a CV based on age group and save it to a JSON file.")
    parser.add_argument("--age_group", type=int, required=True, help="Age group (1: <25, 2: 25-40, 3: >40)")
    parser.add_argument("--output", type=str, help="Path to save the generated CV as a JSON file")  # Made optional
    args = parser.parse_args()

    # Generate the CV
    cv = generate_cv(args.age_group, sector=sector)
    print(cv)

    # Save the CV to the specified JSON file if output path is provided
    if args.output:
        with open(args.output, 'w', encoding='utf-8') as f:
            json.dump(cv, f, ensure_ascii=False, indent=4)
        print(f"CV saved to {args.output}")
    else:
        print("No output path provided, CV not saved.")

if __name__ == "__main__":
    main()