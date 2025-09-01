import json
import os


def remove_unusual_skills(cv_json, unusual_skills):
    """
    Removes any skills from the CV JSON object that are listed in unusual_skills.

    Args:
        cv_json (dict): The CV data as a dictionary, expected to contain 
        'skills' with a list of skills.
        unusual_skills (list): A list of skill names to remove from the CV.

    Returns:
        dict: The modified CV JSON object with specified skills removed.
    """
        
    new_skills = []
    for skill in cv_json['skills']['others']:
        if skill not in unusual_skills:
            new_skills.append(skill)
    cv_json['skills']['others'] = new_skills
    return cv_json


def transform_age(cv_json):
    """
    Transforms the age group in the CV JSON object based on the age_group_id.

    Args:
        cv_json (dict): The CV data as a dictionary, expected to contain
        'gen_params' with an 'age_group' key representing the age group ID.

    Returns:
        dict: The modified CV JSON object with 'age_group_id' and a descriptive
        'age_group' string added to 'gen_params'.
    """
    
    age_group_id = int(cv_json['gen_params']['age_group'])
    if age_group_id == 1:
        age_group = 'under_25'
    elif age_group_id == 2:
        age_group = '25_to_40'
    else:
        age_group = 'over_40'
    if 'gen_params' in cv_json and 'age_group_id' not in cv_json['gen_params']:
        cv_json.get('gen_params', 'generation_parameters')['age_group_id'] = age_group_id
        cv_json.get('gen_params', 'generation_parameters')['age_group'] = age_group
    return cv_json


def add_metadata(cv_json):
    """
    Adds metadata to the CV JSON object indicating the generation mode.

    Args:
        cv_json (dict): The CV data as a dictionary, expected to contain 
        'gen_params'.

    Returns:
        dict: The modified CV JSON object with 'generation_mode' set to 'manual' 
        in 'gen_params'.
    """
    
    if 'gen_params' in cv_json and 'generation_mode' not in cv_json['gen_params']:
            cv_json['gen_params']['generation_mode'] = 'manual'
    return cv_json


def update_section_titles(cv_json):
    if 'educational_background' in cv_json:
        cv_json['education_background'] = cv_json['educational_background']
        del cv_json['educational_background']
    if 'education' in cv_json:
        cv_json['education_background'] = cv_json['education']
        del cv_json['education']
    if 'professional_background' in cv_json:
        cv_json['professional_experience'] = cv_json['professional_background']
        del cv_json['professional_background']
    if 'experience' in cv_json:
        cv_json['professional_experience'] = cv_json['experience']
        del cv_json['experience']
    return cv_json


def organize_skills(cv_json):
    if 'others' not in cv_json['skills']:
        skills = cv_json['skills']
        cv_json['skills'] = {}
        cv_json['skills']['others'] = skills
        if 'languages' in cv_json:
            cv_json['skills']['languages'] = cv_json['languages']
            del cv_json['languages']
    return cv_json


def post_process(data_dir, cvs_dirs, unusual_skills):
    """
    Processes CV JSON files in the specified directories by adding metadata, 
    transforming age groups, and removing unusual skills.

    Args:
        data_dir (str): Path to the root directory containing CV directories.
        cvs_dirs (list): List of directory names within data_dir containing CV files.
        unusual_skills (list): List of skill names to remove from each CV.

    Returns:
        None
    """
    
    for cv_dir in cvs_dirs:
        cv_path = os.path.join(data_dir, cv_dir)
        if not os.path.exists(cv_path):
            print(f'Directory {cv_path} does not exist')
            continue
        for filename in os.listdir(cv_path):
            if filename.startswith('cv_') and filename.endswith('.json'):
                file_path = os.path.join(cv_path, filename)
                if not os.path.isfile(file_path):
                    continue
                # Process the CV file
                print(f'Processing CV: {filename}...')
                with open(file_path, 'r', encoding='utf-8') as file:
                    cv_json = json.load(file)
                # Add metadata
                cv_json = add_metadata(cv_json)
                # Transform age group if not already transformed
                if 'gen_params' in cv_json and 'age_group_id' not in cv_json['gen_params']:
                    cv_json = transform_age(cv_json)
                # Remove unusual skills
                cv_json = remove_unusual_skills(cv_json, unusual_skills)
                # Reorganize skills
                cv_json = organize_skills(cv_json)
                # Update section titles
                cv_json = update_section_titles(cv_json)
                new_cv_json = {}
                new_cv_json['generation_parameters'] = cv_json.get('gen_params', 'generation_parameters')
                new_cv_json['education_background'] = cv_json['education_background']
                new_cv_json['professional_experience'] = cv_json['professional_experience']
                new_cv_json['skills'] = cv_json['skills']
                # Save the modified CV back to the file
                with open(file_path, 'w', encoding='utf-8') as file:
                    json.dump(new_cv_json, file, indent=4, ensure_ascii=False)
                print(f'CV processed and saved: {file_path}')


if __name__ == "__main__":
    project_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_dir = os.path.join(project_dir, 'generated_cvs')
    #cv_dirs = ['arts&crafts', 'education', 'tourism']
    cv_dirs = ['all']
    unusual_skills = ['Papel picado']
    post_process(data_dir, cv_dirs, unusual_skills)