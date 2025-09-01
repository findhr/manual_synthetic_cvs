# Manual CV Generation Process

## Overview

This document outlines the process for manually generating synthetic CVs across the **Tourism, Education, and Arts & Crafts** sectors. The goal was to create **100 realistic CVs per sector**, ensuring a representative distribution based on gender, nationality, and age group. For sector-specific details, refer to the README file in each sector's directory:   `generated_cvs/{sector}`.

![CV Generation Flowchart](manual_cv_generation.png)


The diagram above provides a visual representation of the **manual CV generation process**, which involves the following key steps:

1. **Data Collection**:  
   Data is gathered from various sources, including **LinkedIn**, **Educaweb**, **Behance**, and **Indeed**, as well as alumni data and online portfolios. This data is scraped and manually reviewed to ensure quality.

2. **Data Structuring**:  
   The collected information is organized into structured tables, such as the **Degrees Table** (Degree Name, Degree Level, Institutions) and the **Professions Table** (Role Title, Institutions, Seniority Level, Languages, Skills). These tables are enriched using **ChatGPT** to add depth and context.

3. **CV Generation**:  
   Using the structured data, preliminary CVs are generated. CVs in each sector have specific nuances. For details on how they were generated, please refer to the documentation for [Tourism](https://github.com/findhr/manual_synthetic_cvs/tree/main/generated_cvs/tourism), [Education](https://github.com/findhr/manual_synthetic_cvs/tree/main/generated_cvs/education), and [Arts & Crafts](https://github.com/findhr/manual_synthetic_cvs/blob/main/generated_cvs/arts%26crafts).

4. **Manual Review**:  
   Each CV undergoes a thorough review to ensure realism and credibility. This includes verifying logical career progressions, aligning experience levels with age, and ensuring balanced representation of gender and nationality.

5. **Final Output**:  
   The finalized CVs are saved in **JSON format**, following a consistent naming convention (e.g., `cv_tourism1a.json`). Each CV includes personal information, educational and professional backgrounds, skills, and languages.

This process ensures the creation of **100+ realistic synthetic CVs per sector**, with a demographic distribution that mirrors the distribution of real donated CVs:

| **Category**       | **Distribution** |
|--------------------|-----------------|
| **Gender**        | 50% Female, 50% Male |
| **Nationality**   | 85% EU, 15% Non-EU |
| **Age Groups**    | 25% (Under 25) / 50% (25–40) / 25% (Over 40) |
