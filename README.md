# UFC Fighters Database 2026

## Project Overview

This repository contains the complete workflow used to build a UFC fighters dataset from scratch using web scraping, followed by data cleaning, dataset merging and exploratory data analysis.

Instead of using an existing MMA dataset, I collected the data directly from the official UFC website using the Playwright library. First, I scraped the list of UFC fighters. Then, by looping through each fighter's profile page, I collected their career statistics from the official athlete pages. These two datasets were later cleaned and merged into a single dataset.

The project was mainly built to practice web scraping, data cleaning, feature preparation and exploratory data analysis while creating a dataset that can be used for future machine learning projects.

---

## Dataset

The final dataset contains detailed information about UFC fighters by combining profile information with career statistics.

### Fighter Profile Features

- Fighter name
- Nickname
- Height
- Weight
- Reach
- Stance
- Date of birth
- Age
- Record
- Weight class

### Fighter Statistics

- Significant strikes landed per minute
- Significant strike accuracy
- Significant strike defence
- Average takedowns
- Takedown accuracy
- Takedown defence
- Submission attempts
- Win statistics
- Other career performance metrics

---

## Project Workflow

The project was completed in the following stages:

1. Scrape fighter profile information using Playwright.
2. Scrape fighter statistics using Playwright and fighters dataset.
3. Clean and preprocess both datasets.
4. Handle missing values and standardize columns.
5. Merge both datasets into a single dataset.
6. Perform exploratory data analysis (EDA).

---

## Exploratory Data Analysis

The EDA notebook explores several aspects of the dataset, including:

- Dataset quality assessment
- Missing value analysis
- Distribution of fighter age, height and reach
- Weight class analysis
- Career statistics distribution
- Relationships between fight result and other features
- Correlation analysis between numerical features

The analysis was mainly performed to understand the overall structure of the dataset and identify patterns that could be useful for future machine learning applications.

---

## Tools Used

- Python
- Playwright
- Pandas
- NumPy
- Matplotlib
- Seaborn
- Jupyter Notebook
- VS Code

---

## Repository Structure

```
├── data/
│   ├── raw/
│   ├── processed/
│   └── final/
│
├── notebooks/
│   ├── fighters_scraper.py
│   ├── statistics_scraper.py
│   ├── data_cleaning.ipynb
│   └── EDA.ipynb
│
├── README.md
├── requirements.txt
└── .gitignore
```

---

## Future Improvements

Some ideas I plan to work on in future versions are:

- Update the dataset periodically.
- Build machine learning models using the dataset.
- Create interactive dashboards for fighter analysis.

---

## Kaggle Dataset

The complete dataset is also available on Kaggle:

**UFC Fighters Database 2026**
https://www.kaggle.com/datasets/abhinavrana4140/ufc-fighters-database-2026

---

## Author

**Abhinav Rana**

This project is part of my data analytics and machine learning learning journey. Feedback and suggestions are always welcome.