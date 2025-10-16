import pandas as pd
import sqlite3
import matplotlib.pyplot as plt
import seaborn as sns

# Create a virtual environment - python3 -m venv venv & source venv/bin/activate
# This is like Docker - But, Docker has OS and other dependencies, too. 

# Download the data directly from the github
url = "https://raw.githubusercontent.com/datasciencedojo/datasets/master/titanic.csv"
df = pd.read_csv(url)
df.to_csv("titanic.csv", index=False)
print(f"✓ Downloaded {len(df)} rows to 'titanic.csv'")

sns.set_style("whitegrid")  
plt.rcParams['figure.figsize'] = (10, 6)  

# Use SQLite3 in-memory database.
print("Loading data into SQLite database...")
df = pd.read_csv("titanic.csv")

conn = sqlite3.connect("titanic.db")

# passenger is the name of the SQL Table.
df.to_sql('passenger', conn, if_exists='replace', index=False) 

print("=" * 60)
print("Titanic dataset analysis (using SQLite)")
print("=" * 60)

# iloc is the location of the data and in this case there's only one. Index is 0.
# use f-string as template literal like in backticks in JavaScript.
print("\n1. How many passengers were on the Titanic?")  
query = "SELECT COUNT(*) as total FROM passenger"
result = pd.read_sql_query(query, conn)
total_passenger = result['total'].iloc[0]
print(f"Total passenger: {total_passenger}")

# PRAGMA is not standard SQL keyword, but specific to SQLite keyword telling SQLite to expect a special command.
# table_info a specific PRAGMA keyword that returns columns of the table. 
print("\n2. What columns do we have?")  
query = "PRAGMA table_info(passenger)" 
columns_info = pd.read_sql_query(query, conn)
print(columns_info['name'].tolist())

# pd.read_sql_query is like jdbcTemplate.query in Spring Boot.
# This interacts at low-level with database.
print("\n3. Show the first 10 passengers")
query = "SELECT * FROM passenger LIMIT 10"
print(pd.read_sql_query(query, conn))

print("\n4. What percentage of passengers survived")
query = "SELECT AVG(Survived) * 100 as survival_rate FROM passenger"  
result = pd.read_sql_query(query, conn)
survival_rate = result['survival_rate'].iloc[0]
print(f"Survival rate: {survival_rate:.1f}%") 

print("\n5. What was the average age of passengers")
query = "SELECT AVG(Age) as avg_age FROM passenger WHERE Age IS NOT NULL"  
result = pd.read_sql_query(query, conn)
avg_age = result['avg_age'].iloc[0]
print(f"Average age: {avg_age:.1f} years")

print("\n6. How many passengers were in each class?")
query = "SELECT Pclass, COUNT(*) as count FROM passenger GROUP BY Pclass ORDER BY Pclass"  
class_distribution = pd.read_sql_query(query, conn)
print(class_distribution) 

print("\n7. Did men or women have a better survival rate?")
query = "SELECT Sex, AVG(Survived) * 100 as survival_rate FROM passenger GROUP BY Sex"  
survival_by_gender = pd.read_sql_query(query, conn)
print(survival_by_gender)  

print("\n8. What was the most expensive ticket?") 
query = "SELECT MAX(Fare) as max_fare FROM passenger"  
result = pd.read_sql_query(query, conn)
max_fare = result['max_fare'].iloc[0]
print(f"Most Expensive ticket: ${max_fare:.2f}") 

print("\n9. Show me all passengers who survived and were in 1st class")
query = "SELECT Name, Age, Sex, Fare FROM passenger WHERE Survived = 1 AND Pclass = 1 LIMIT 5"  
first_class_survivors = pd.read_sql_query(query, conn)
print(f"Showing first 5 first class survivors:")
print(first_class_survivors)

print("\n10. What was the survival rate by passenger class?")
query = "SELECT Pclass, AVG(Survived) * 100 as survival_rate FROM passenger GROUP BY Pclass ORDER BY Pclass"  
survival_by_class = pd.read_sql_query(query, conn)
print(survival_by_class)  

print("\n" + "=" * 60)
print("More query Practice")
print("=" * 60)

print("\n11. Survival rate by class AND gender")  
query = "SELECT Pclass, Sex, COUNT(*) as total, SUM(Survived) as survived, ROUND(AVG(Survived) * 100,1) as survival_rate FROM passenger GROUP BY Pclass, Sex ORDER BY Pclass, Sex"  
survival_detailed = pd.read_sql_query(query, conn)
print(survival_detailed)

print("\n12. Average fare by class and survival status")
query = "SELECT Pclass, CASE WHEN Survived = 1 THEN 'Survived' ELSE 'Died' END as Status, ROUND(AVG(Fare), 2) as avg_fare FROM passenger WHERE Fare IS NOT NULL GROUP BY Pclass, Survived ORDER BY Pclass, Survived DESC"  
print(pd.read_sql_query(query, conn))

# We can just use 'ORDER BY AgeGroup', but if we change the label, the order of data may change. 
print("\n13. Age distribution by survival status")
query = """
SELECT 
    CASE 
        WHEN Age < 18 THEN '0-17'
        WHEN Age < 30 THEN '18-29'
        WHEN Age < 50 THEN '30-49'
        ELSE '50+'
    END as AgeGroup,
    COUNT(*) as total, 
    SUM(Survived) as survived,
    ROUND(AVG(Survived) * 100, 1) as survival_rate
FROM passenger
WHERE Age IS NOT NULL
GROUP BY AgeGroup
ORDER BY 
    CASE
        WHEN Age < 18 THEN 1
        WHEN Age < 30 THEN 2
        WHEN Age < 50 THEN 3
        ELSE 4
    END
"""  
age_survival = pd.read_sql_query(query, conn)
print(age_survival)

print("\n14. Top 10 most expensive tickets with passengers details")
query = "SELECT Name, Sex, Age, Pclass, Fare, Survived FROM passenger WHERE Fare IS NOT NULL ORDER BY Fare DESC LIMIT 10" 
print(pd.read_sql_query(query, conn))

print("\n15. Family size impact on survival")
query = "SELECT (SibSp + Parch) as FamilySize, COUNT(*) as total, ROUND(AVG(Survived) * 100, 1) as survival_rate FROM passenger GROUP BY FamilySize ORDER BY FamilySize"
family_survival = pd.read_sql_query(query, conn)
print(family_survival)

print("\n16: How many children (age < 18) were on board?")
query = "SELECT COUNT(*) as children_count FROM passenger WHERE Age < 18"
result = pd.read_sql_query(query, conn)  
children_count = result['children_count'].iloc[0]
print(f"Children on board: {children_count}")

print("\n17. What was the survival rate for children vs adults?")
query = "SELECT CASE WHEN Age < 18 THEN 'Child' ELSE 'Adult' END as AgeGroup, AVG(Survived) * 100 as survival_rate FROM passenger WHERE Age IS NOT NULL GROUP BY AgeGroup"  
survival_by_age = pd.read_sql_query(query, conn)
print(survival_by_age)

print("\n18. Who paid the most expensive fare?")
query = "SELECT Name, Fare, Pclass FROM passenger WHERE Fare = (SELECT MAX(Fare) FROM passenger)"  
result = pd.read_sql_query(query, conn)
print(result)

# If we need to create a column, we can create it with case when & as
print("\n19 How many people were traveling alone vs with family?")
query = "SELECT CASE WHEN (SibSp + Parch) = 0 THEN 'Alone' ELSE 'With Family' END as TravelGroup, COUNT(*) as count FROM passenger GROUP BY TravelGroup"  
travel_distribution = pd.read_sql_query(query, conn)
print(travel_distribution)

print("\n20. Did Traveling with family affect survival?")
query = "SELECT CASE WHEN (SibSp + Parch) = 0 THEN 'Alone' ELSE 'With Family' END as TravelGroup, AVG(Survived) * 100 as survival_rate FROM passenger GROUP BY TravelGroup"  
survival_by_family = pd.read_sql_query(query, conn) 
print(survival_by_family)

print("\n21. What was the youngest passenger?")
query = "SELECT MIN(Age) as youngest FROM passenger WHERE Age IS NOT NULL"  
result = pd.read_sql_query(query, conn)
print(f"Youngest passenger: {result['youngest'].iloc[0]} years old")  

print("\n22. How many passengers embarked from each port?")
query = "SELECT Embarked, COUNT(*) as count FROM passenger WHERE Embarked IS NOT NULL GROUP BY Embarked ORDER BY Embarked"  
embarked_distribution = pd.read_sql_query(query, conn)
print(embarked_distribution)

# There are pearson, spearman, and kendall correlations. pearson assumes normal distribution. 
# spearman and kendall use rankings to calculate the correlation. 
# if method='pearson' is skipped, the default is 'pearson' correlation. 
print("\n23. What's the correlation between age and fare?")  
query = "SELECT Age, Fare FROM passenger WHERE Age IS NOT NULL AND Fare IS NOT NULL" 
age_fare_data = pd.read_sql_query(query, conn)
correlation = age_fare_data['Age'].corr(age_fare_data['Fare'])
print(f"Correlation between Age and Fare: {correlation:.3f}")  


# Visualizations 
print("\n" + "=" * 60)
print("Generating visualizations")
print("=" * 60)

fig = plt.figure(figsize=(16,12))

# ax = plt.subplot(rows, cols, position). Think of the position as canvas number
# color is the color of the bar or other graph component. Get used to common setting like set_title, set_ylabel, set_xlabel, etc

# 1. Survival Rate by Gender
ax1 = plt.subplot(3, 3, 1)
survival_by_gender.plot(x='Sex', y='survival_rate', kind='bar', ax=ax1, color=['#e74c3c', '#3498db'], legend=False)
ax1.set_title('Survival Rate by Gender', fontsize=12, fontweight='bold')
ax1.set_ylabel('Survival Rate (%)')
ax1.set_xlabel('Gender')
plt.xticks(rotation=0)

# 2. Survival Rate by Class
ax2 = plt.subplot(3, 3, 2)
survival_by_class.plot(x='Pclass', y='survival_rate', kind='bar', ax=ax2, color=['#2ecc71', '#f39c12', '#e74c3c'], legend=False)
ax2.set_title('Survival Rate by Class', fontsize=12, fontweight='bold')
ax2.set_ylabel('Survival Rate (%)')
ax2.set_xlabel('Passenger Class')
plt.xticks(rotation=0)

# 3. Class Distribution
ax3 = plt.subplot(3, 3, 3)
ax3.pie(class_distribution['count'], labels=[f'Class {c}' for c in class_distribution['Pclass']], 
        autopct='%1.1f%%', colors=['#2ecc71', '#f39c12', '#e74c3c'], startangle=90)
ax3.set_title('Passenger Distribution by Class', fontsize=12, fontweight='bold')

# 4. Age Distribution - Histogram - linestyle -> dash line
ax4 = plt.subplot(3, 3, 4)
query = "SELECT Age FROM passenger WHERE Age IS NOT NULL"  
ages = pd.read_sql_query(query, conn)
ax4.hist(ages['Age'], bins=30, color='#3498db', edgecolor='black', alpha=0.7)
ax4.set_title('Age Distribution', fontsize=12, fontweight='bold')
ax4.set_xlabel('Age')
ax4.set_ylabel('Frequency')
ax4.axvline(avg_age, color='red', linestyle='--', linewidth=2, label=f'Mean: {avg_age:.1f}')
ax4.legend()

# 5. Survival by Age Group
ax5 = plt.subplot(3, 3, 5)
survival_by_age.plot(x='AgeGroup', y='survival_rate', kind='bar', ax=ax5, color=['#9b59b6', '#1abc9c'], legend=False)
ax5.set_title('Survival Rate: Children vs Adults', fontsize=12, fontweight='bold')
ax5.set_ylabel('Survival Rate (%)')
ax5.set_xlabel('Age Group')
plt.xticks(rotation=0)

# 6. Travel Group Distribution
ax6 = plt.subplot(3, 3, 6)
ax6.pie(travel_distribution['count'], labels=travel_distribution['TravelGroup'], 
        autopct='%1.1f%%', colors=['#e67e22', '#16a085'], startangle=90)
ax6.set_title('Traveling Alone vs With Family', fontsize=12, fontweight='bold')

# 7. Fare Distribution by Class
ax7 = plt.subplot(3, 3, 7)
query = "SELECT Pclass, Fare FROM passenger WHERE Fare IS NOT NULL"
fare_by_class = pd.read_sql_query(query, conn)  
fare_by_class.boxplot(column='Fare', by='Pclass', ax=ax7)
ax7.set_title('Fare Distribution by Class', fontsize=12, fontweight='bold')
ax7.set_xlabel('Passenger Class')
ax7.set_ylabel('Fare ($)')
plt.suptitle('')

# 8. Survival by Family Size
ax8 = plt.subplot(3, 3, 8)
family_survival.plot(x='FamilySize', y='survival_rate', kind='line', ax=ax8, 
                     marker='o', color='#e74c3c', linewidth=2)
ax8.set_title('Survival Rate by Family Size', fontsize=12, fontweight='bold')
ax8.set_xlabel('Family Size')
ax8.set_ylabel('Survival Rate (%)')
ax8.grid(True, alpha=0.3)

# 9. Detailed Survival Heatmap
ax9 = plt.subplot(3, 3, 9)
pivot_data = survival_detailed.pivot(index='Pclass', columns='Sex', values='survival_rate')
sns.heatmap(pivot_data, annot=True, fmt='.1f', cmap='RdYlGn', ax=ax9, cbar_kws={'label': 'Survival Rate (%)'})
ax9.set_title('Survival Rate by Class & Gender', fontsize=12, fontweight='bold')
ax9.set_xlabel('Gender')
ax9.set_ylabel('Passenger Class')

plt.tight_layout()
plt.savefig('titanic_analysis.png', dpi=300, bbox_inches='tight')
print("✓ Saved visualization: titanic_analysis.png")

# Create additional detailed visualizations
fig2, axes = plt.subplots(2, 2, figsize=(14, 10))

# Age vs Fare scatter plot
axes[0, 0].scatter(age_fare_data['Age'], age_fare_data['Fare'], alpha=0.5, color='#3498db')
axes[0, 0].set_title('Age vs Fare Correlation', fontsize=12, fontweight='bold')
axes[0, 0].set_xlabel('Age')
axes[0, 0].set_ylabel('Fare ($)')
axes[0, 0].text(0.05, 0.95, f'Correlation: {correlation:.3f}', 
                transform=axes[0, 0].transAxes, fontsize=10, verticalalignment='top',
                bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))

# Embarked distribution
axes[0, 1].bar(embarked_distribution['Embarked'], embarked_distribution['count'], 
               color=['#e74c3c', '#3498db', '#2ecc71'])
axes[0, 1].set_title('Embarkation Port Distribution', fontsize=12, fontweight='bold')
axes[0, 1].set_xlabel('Port')
axes[0, 1].set_ylabel('Number of Passengers')

# Survival by travel group
axes[1, 0].bar(survival_by_family['TravelGroup'], survival_by_family['survival_rate'],
               color=['#e67e22', '#16a085'])
axes[1, 0].set_title('Survival Rate: Alone vs With Family', fontsize=12, fontweight='bold')
axes[1, 0].set_xlabel('Travel Group')
axes[1, 0].set_ylabel('Survival Rate (%)')

# Age range survival
axes[1, 1].bar(age_survival['AgeGroup'], age_survival['survival_rate'],  
               color=['#9b59b6', '#1abc9c', '#f39c12', '#e74c3c'])
axes[1, 1].set_title('Survival Rate by Age Range', fontsize=12, fontweight='bold')
axes[1, 1].set_xlabel('Age Range')
axes[1, 1].set_ylabel('Survival Rate (%)')

plt.tight_layout()
plt.savefig('titanic_detailed_analysis.png', dpi=300, bbox_inches='tight')
print("✓ Saved visualization: titanic_detailed_analysis.png")

print("\n" + "=" * 60)
print("Analysis Complete")
print("=" * 60)

# Create summary using SQL
# Here, I am inserting string literal to add fixed label. String literal should be used with single quotations. 
query = """
SELECT 
    'Total Passengers' as Metric,
    COUNT(*) as Value
FROM passenger
UNION ALL
SELECT 
    'Survival Rate',
    ROUND(AVG(Survived) * 100, 1) || '%'
FROM passenger
UNION ALL
SELECT 
    'Average Age',
    ROUND(AVG(Age), 1)
FROM passenger
WHERE Age IS NOT NULL
UNION ALL
SELECT 
    'Children Count',
    COUNT(*)
FROM passenger
WHERE Age < 18
""" 
summary = pd.read_sql_query(query, conn)
print("\nSummary:")
print(summary)

summary.to_csv("titanic_summary.csv", index=False)
print("\nSummary saved to 'titanic_summary.csv'")

conn.close()
print("Database connection closed.")
print("\n✓ All visualizations saved successfully!")