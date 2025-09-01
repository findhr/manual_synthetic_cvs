import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
import ast
import json
import argparse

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

def sample_duration(mean=48, sigma=0.5, min_duration=1, max_duration=240, distribution="lognormal"):
    """
    Sample a realistic role duration using a specified distribution.

    Args:
        mean (float): The typical role duration in months (median for log-normal, mean for normal).
        sigma (float): Spread of the distribution.
        min_duration (int): Minimum possible duration (months).
        max_duration (int): Maximum possible duration (months).
        distribution (str): The type of distribution to use ('lognormal' or 'normal').

    Returns:
        int: A sampled duration in months.
    """
    if distribution == "lognormal":
        # Log-normal distribution
        duration = np.random.lognormal(mean=np.log(mean), sigma=sigma)
    elif distribution == "normal":
        # Normal distribution
        duration = np.random.normal(loc=mean, scale=sigma * mean)
    else:
        raise ValueError("Unsupported distribution type. Use 'lognormal' or 'normal'.")

    # Ensure the value is within the min and max bounds
    duration = max(min_duration, min(max_duration, int(duration)))
    return duration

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

        # Align next start_date to January or September and check it doesn't exceed today
        if next_start_date > today:
            break  # Stop if the next start date is in the future

        next_year = next_start_date.year if next_start_date.month < 9 else next_start_date.year + 1
        start_date = datetime(next_year, random.choice([1, 9]), 1)

        # Increment level (0 → 1 → 2)
        level = min(level + 1, 2)  # Cap level at master's level

    return educational_background

def generate_professional_background(age_group, educational_background, role_counts=None):
    """Generate the professional background section of the CV with roles lasting up to the present."""
    if role_counts is None:
        role_counts = {
            1: np.random.randint(1, 4),  # Early career
            2: np.random.randint(4, 8),  # Mid-level
            3: np.random.randint(5, 12)  # Senior
        }

    professional_background = []
    skills = []
    today = datetime.now()  # Current date to set the end_date of the last job

    # Initialize the timeline based on the first educational degree
    first_degree_end_date = datetime.strptime(educational_background[0]["end_date"], "%B %Y")
    current_date = first_degree_end_date + timedelta(days=random.randint(0, 365))  # Start first job within one year after graduation

    def add_roles(role_list, total_months):
        """Add roles to cover the total_months from current_date to today."""
        nonlocal current_date
        
        while total_months > 0 and current_date < today:
            role = np.random.choice(role_list)

            if role in professions["Role"].values:
                # Generate duration (minimum 6 months to ensure realism)
                duration_months = min(sample_duration(mean=48, sigma=0.5), total_months)
                end_date = min(today, current_date + timedelta(days=duration_months * 30))
                start_date = current_date
                current_date = end_date  # Move to the end of this role

                # Format dates
                start_date_str = start_date.strftime("%B %Y")
                end_date_str = "Present" if end_date.strftime("%B %Y") == today.strftime("%B %Y") else end_date.strftime("%B %Y")
                
                # Calculate duration in years and months
                duration_years = duration_months // 12
                duration_remaining_months = duration_months % 12
               
                
                institutions = professions.loc[professions["Role"] == role, "Companies"].values[0]
                institution = np.random.choice(institutions).item()
                institution = np.random.choice(institutions).item()

                # Append role to professional background
                professional_background.append({
                    "role": role.capitalize(),
                    "start_date": start_date_str,
                    "end_date": end_date_str,
                    "duration": f"{duration_years} years, {duration_remaining_months} months" if duration_years else f"{duration_months} months",
                    "duration_months": str(duration_months),
                    "institution": institution.capitalize()
                })

                # Add skills and reduce the remaining months
                skills.extend(professions.loc[professions["Role"] == role, "Skills"].values[0])
                total_months -= duration_months
            else:
                print("Role not found")
    # Calculate total months to cover
    total_months = (today - current_date).days // 30
    # Get role list based on educational background
    roles = []
    for item in educational_background:
        try:
            role_list = degrees_professions[item['degree'].capitalize().replace("+", "and")]
            roles += role_list
        except KeyError:
            print(f"KeyError: {item['degree']} not found in degrees_professions")
            continue

    # If roles exist, add them to cover the total months
    if roles:
        add_roles(roles, total_months)

    # Deduplicate skills and prepare for selection
    skills = list(set(skills))

    if skills:
        n_skills = np.random.randint(min(len(skills), 5) - 1, len(skills))
        selected_skills = np.random.choice(skills, n_skills, replace=False).tolist()
    else:
        selected_skills = []

    # Select languages
    n_languages = np.random.randint(1,4)  # Proportional to skills
    languages = np.random.choice(eu_languages, n_languages, replace=False).tolist()
    languages.append("Spanish")

    return professional_background, selected_skills, languages

def generate_cv(age_group, random_seed=None, degrees_institutions_file=False, sector=""):
    """Generate the complete CV with optional random seed for reproducibility."""
    if random_seed is not None:
        # Set the random seed if provided
        random.seed(random_seed)
        np.random.seed(random_seed)
    # Generate educational background
    educational_background = generate_educational_background(age_group, degrees_institutions_file=degrees_institutions_file)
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
sector = "education"
# Degrees and institutions info in one file
degrees_institutions = pd.read_csv(f"../tables/{sector}/degrees_and_institutions_info.csv")
degrees_institutions["Institution"] = degrees_institutions["Institution"].apply(ast.literal_eval)

# Degrees and institutions info in separate files
degrees_info = pd.read_csv(f"../tables/{sector}/degrees_info.csv")
with open(f"../tables/{sector}/institutions.json", 'r') as json_file:
    institutions = json.load(json_file)                                                                                                                                                            

with open(f"../tables/{sector}/degrees_professions.json", 'r') as json_file:
    degrees_professions = json.load(json_file)
    
professions = pd.read_csv(f"../tables/{sector}/professions.csv")
professions["Companies"] = professions["Companies"].fillna("[]").apply(ast.literal_eval)
professions["Skills"] = professions["Skills"].fillna("[]").apply(ast.literal_eval)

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
