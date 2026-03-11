import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import warnings
warnings.filterwarnings('ignore')

print("Loading data...")
df = pd.read_csv('Crimes_-_2001_to_Present.csv')
print(f"✅ Loaded {len(df):,} rows!")

# Sample নেবো — দ্রুত কাজ করবে
df = df.sample(200000, random_state=42)
df['Date'] = pd.to_datetime(df['Date'], errors='coerce')
df['Year'] = df['Date'].dt.year
df['Month'] = df['Date'].dt.month
df['Hour'] = df['Date'].dt.hour

print("Analyzing...")

# === Chart 1: Top 10 Crime Types ===
fig, axes = plt.subplots(2, 2, figsize=(16, 12))
fig.suptitle('Chicago Crime Data Analysis\nby Jesan Khan',
    fontsize=18, fontweight='bold', y=1.01)

top_crimes = df['Primary Type'].value_counts().head(10)
colors1 = plt.cm.Reds_r([i/10 for i in range(10)])
axes[0,0].barh(top_crimes.index, top_crimes.values, color=colors1)
axes[0,0].set_title('Top 10 Crime Types', fontweight='bold', fontsize=13)
axes[0,0].set_xlabel('Number of Crimes')
for i, v in enumerate(top_crimes.values):
    axes[0,0].text(v+100, i, f'{v:,}', va='center', fontsize=9)

# === Chart 2: Crimes Per Year ===
yearly = df.groupby('Year').size().sort_index()
yearly = yearly[(yearly.index >= 2010) & (yearly.index <= 2023)]
axes[0,1].plot(yearly.index, yearly.values,
    color='#e74c3c', linewidth=2.5, marker='o', markersize=6)
axes[0,1].fill_between(yearly.index, yearly.values, alpha=0.2, color='#e74c3c')
axes[0,1].set_title('Crimes Per Year (2010-2023)', fontweight='bold', fontsize=13)
axes[0,1].set_xlabel('Year')
axes[0,1].set_ylabel('Number of Crimes')
axes[0,1].grid(True, alpha=0.3)

# === Chart 3: Crimes by Hour ===
hourly = df.groupby('Hour').size()
bar_colors = ['#2ecc71' if h in range(6,18) else '#e74c3c' for h in hourly.index]
axes[1,0].bar(hourly.index, hourly.values, color=bar_colors, edgecolor='white')
axes[1,0].set_title('Crimes by Hour of Day', fontweight='bold', fontsize=13)
axes[1,0].set_xlabel('Hour (24h)')
axes[1,0].set_ylabel('Number of Crimes')
day = mpatches.Patch(color='#2ecc71', label='Daytime (6AM-6PM)')
night = mpatches.Patch(color='#e74c3c', label='Nighttime')
axes[1,0].legend(handles=[day, night])
axes[1,0].grid(True, alpha=0.3, axis='y')

# === Chart 4: Arrest Rate by Top Crime ===
arrest_rate = df.groupby('Primary Type')['Arrest'].mean().sort_values(ascending=False).head(10)
colors4 = ['#27ae60' if v > 0.3 else '#e74c3c' for v in arrest_rate.values]
axes[1,1].barh(arrest_rate.index, arrest_rate.values * 100, color=colors4)
axes[1,1].set_title('Arrest Rate by Crime Type (%)', fontweight='bold', fontsize=13)
axes[1,1].set_xlabel('Arrest Rate (%)')
axes[1,1].axvline(x=30, color='black', linestyle='--', alpha=0.5, label='30% line')
axes[1,1].legend()
for i, v in enumerate(arrest_rate.values):
    axes[1,1].text(v*100+0.5, i, f'{v*100:.1f}%', va='center', fontsize=9)

plt.tight_layout()
plt.savefig('crime_analysis.png', dpi=150, bbox_inches='tight')
print("✅ Chart saved: crime_analysis.png")

# === SQL Analysis ===
import sqlite3
conn = sqlite3.connect('crime.db')
df.to_sql('crimes', conn, if_exists='replace', index=False)

print("\n📊 SQL Analysis Results:")
print("="*50)

q1 = pd.read_sql("""
    SELECT "Primary Type", COUNT(*) as Total,
    ROUND(AVG(CASE WHEN Arrest='True' THEN 1 ELSE 0 END)*100, 1) as Arrest_Rate
    FROM crimes GROUP BY "Primary Type"
    ORDER BY Total DESC LIMIT 5
""", conn)
print("\n🔴 Top 5 Crimes:")
print(q1.to_string(index=False))

q2 = pd.read_sql("""
    SELECT "Location Description", COUNT(*) as Total
    FROM crimes GROUP BY "Location Description"
    ORDER BY Total DESC LIMIT 5
""", conn)
print("\n📍 Top 5 Crime Locations:")
print(q2.to_string(index=False))

q3 = pd.read_sql("""
    SELECT Year, COUNT(*) as Total
    FROM crimes WHERE Year >= 2018
    GROUP BY Year ORDER BY Year
""", conn)
print("\n📅 Recent Years Crime Count:")
print(q3.to_string(index=False))

conn.close()
print("\n✅ Analysis Complete!")
plt.show()