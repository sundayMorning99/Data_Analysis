titanic_analysis.py - The main executable script containing all Python code and 23 SQL queries.
titanic.csv - The raw Titanic dataset downloaded from the Data Science Dojo GitHub.
titanic_analysis.png - Consolidated visualization output (9 plots) summarizing key metrics.
titanic_detailed_analysis.png - Secondary visualization output (4 plots) including correlation and distribution.
titanic_summary.csv - A small CSV file containing a final 4-metric summary.

Prerequisites
You need Python 3.x and the following libraries installed:

pip install pandas matplotlib seaborn sqlalchemy

The script concludes by running a UNION ALL query to produce a quick, labeled summary table:
Metric	          Value
Total Passengers	891
Survival Rate	  ≈38.4%
Average Age	    ≈29.7
Children Count	Count<18
