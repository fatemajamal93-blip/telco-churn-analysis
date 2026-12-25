"""Telco Customer Churn Analysis (Teleconfia, Florida)
Personal data analytics portfolio project, exported from telco_churn_analysis.ipynb.
Run from this folder so data/telco_churn.db is found.
"""


# ======================================================================
# 1) Einlesen der Daten
# ======================================================================

# In[7]:
# module import
import pandas as pd
import sqlalchemy as sa

# Inspect tables
engine = sa.create_engine("sqlite:///data/telco_churn.db")
connection = engine.connect()
inspector = sa.inspect(engine)
inspector.get_table_names()


# Read tables using LIMIT and print them to get a short overview
query_string = '''
    SELECT *
    fROM churn_data
    --LIMIT 5
'''
df_churn = pd.read_sql(query_string, connection)
print(df_churn.head(),'\n')
print(df_churn.shape,'\n')
print(df_churn.loc[:,'local_area_code'].unique(),'\n')
print(df_churn.isna().sum(),'\n')



query_string = '''
    SELECT *
    fROM cities
    --LIMIT 5
'''
df_cities = pd.read_sql(query_string, connection)
print(df_cities.head(),'\n')
print(df_cities.shape,'\n')
print(df_cities.loc[:,'area_code'].unique(),'\n')

# In[8]:
# Write SQL query to join the tables
query_string = '''
SELECT *
FROM churn_data
JOIN cities
ON churn_data.local_area_code = cities.area_code
'''

# Read complete data using the sql query.
df = pd.read_sql(query_string,connection)
print(df.shape,'\n')

df

# In[9]:
# Close connection
connection.close()

# ======================================================================
# 2) Überprüfung und Reinigung der Daten
# ======================================================================

# In[12]:
# Check the dtypes
print(df.dtypes,'\n')

cat_col = ['international_plan'
           , 'voice_mail_plan'
           , 'churn'
           , 'local_area_code'
           , 'phone_num'
           , 'city']

int_col = ['account_length'
           , 'customer_service_calls']

float_col = ['total_day_minutes'
           , 'total_day_charge'
           , 'total_eve_minutes'
           , 'total_eve_charge'
           , 'total_night_minutes'
           ,'total_night_charge']

for col in cat_col:
    df.loc[:,col] = df.loc[:,col].astype('category')
    
for col in int_col:
    df.loc[:,col] = df.loc[:,col].astype('int16')
    
for col in float_col:
    df.loc[:,col] = df.loc[:,col].astype('float32')
print(df.dtypes,'\n')


######################################################################
#redundante/doppelte Spalten
df = df.drop('area_code', axis = 1)
df.columns

# In[13]:
#check for wrong values in int_col
import numpy as np

print(df.describe())

    
#in customer_service_calls min = -2
mask = df.loc[:, 'customer_service_calls'] < 0
df.loc[mask,:].shape

# replace all -1 and -2 -values in "customer_service_calls" by NaN
df.loc[mask,'customer_service_calls'] = np.nan

############################################################################
#check for wrong values in cat_col

print(df.loc[:, 'international_plan'].unique())
print(df.loc[:, 'voice_mail_plan'].unique())
print(df.loc[:, 'churn'].unique())
print(df.loc[:, 'local_area_code'].unique())
print(df.loc[:, 'city'].unique())

# In[14]:
#check the missing values
print(df.isna().sum(), '\n')

missing_cols = [
    'number_vmail_messages',
    'total_day_calls',
    'total_eve_calls',
    'total_night_calls'
]

mask = df.loc[:, missing_cols].isna().any(axis=1)
print(df.loc[mask,missing_cols], '\n')


# convert column to numeric format
for col in missing_cols:
    df.loc[:,col] = pd.to_numeric(df.loc[:,col], errors='coerce')
    
for col in missing_cols:
    df.loc[:,col] = df.loc[:,col].astype('float32')
    

print(df.dtypes)

# ======================================================================
# 3) Die vier Stadtgebiete mit der höchsten Kundenabwanderung
# ======================================================================

# In[17]:
# Calculate overall churn ratio in the dataset
churn_ratio = pd.crosstab(index = df.loc[:,'churn'], columns = 'count', normalize = 'columns')
print(churn_ratio, '\n')

# Calculate churn ratio based on the city
churn_city = pd.crosstab(index = df.loc[:,'churn'], columns = df.loc[:,'city'], normalize = 'columns')
print(churn_city.head(4), '\n')
churn_city = churn_city.iloc[1, :].sort_values(ascending = False)
print(churn_city.head(4), '\n')

# Check if number of datapoints for every city is reasonable.
city_count = pd.crosstab(index = df.loc[:,'city'], columns = 'count')
print(city_count, '\n')

# ======================================================================
# 4a) Kategorische Variable als Indikator für Kundenabwanderung
# ======================================================================

# In[20]:
# Check 'international_plan'
print(pd.crosstab(index = df.loc[:,'churn'], columns = df.loc[:, 'international_plan'], normalize='columns'), '\n')

# Check 'voice_mail_plan'
print(pd.crosstab(index = df.loc[:,'churn'], columns = df.loc[:, 'voice_mail_plan'], normalize='columns'), '\n')

# Select customers based on categorical data
mask = (df.loc[:, 'international_plan'] == 'yes') & (df.loc[:, 'churn'] == 0)

custumers_categorical = df.loc[mask,:]
# custumers_categorical = df.loc[mask,'phone_num']   # alternativ
custumers_categorical

# ======================================================================
# 4b) Ganzzahlige Variable als Indikator und Festlegung des Grenzwerts
# ======================================================================

# In[23]:
# %matplotlib inline
import matplotlib.pyplot as plt

# How many unique values are in each column?
int_cols = ['account_length'
            , 'number_vmail_messages'
            , 'total_day_calls'
            , 'total_eve_calls'
            , 'total_night_calls'
            , 'customer_service_calls']
for col in int_cols:
    print(col, df.loc[:,col].unique(), '\n')
    print('length', len(df.loc[:,col].unique()), '\n')
# Check customer_service_calls as a possible indicator for churn, be treated similarly to a categorical variable.
customer_service_calls_churn = pd.crosstab(index = df.loc[:,'churn']
                                           , columns = df.loc[:, 'customer_service_calls']
                                           , normalize='columns')
print(customer_service_calls_churn)
service_churn_ratio = customer_service_calls_churn.loc[1, :]
fig, ax = plt.subplots(figsize=(10, 6))
service_churn_ratio.plot(kind = 'bar', ax = ax)
ax.set(ylabel='Churn Rate', title='Churn Rate by Number of Customer Service Calls')
ax.annotate(text = 'Deutlischer Anschtieg ab 4 Anrufen',
            xy = (4, service_churn_ratio.loc[4]),
            xytext =(2, 0.63),
            arrowprops=dict(facecolor = 'black'))

# Set the threshold at 4 customer service calls
mask = (df.loc[:,'customer_service_calls'] >=4) & (df.loc[:, 'churn'] == 0)

# Select customers based on integer column
customer_service_calls_mask = df.loc[mask,:]
customer_service_calls_mask

# In[24]:
# %matplotlib inline
import matplotlib.pyplot as plt
import seaborn as sns

# Check other integer columns with boxplots or histograms
fig, ax = plt.subplots(nrows=2, ncols=3, figsize=(16, 9))

ax = ax.flatten()

sns.boxplot(y='account_length',
            x='churn',
            data = df,
            ax=ax[0])
sns.boxplot(y='number_vmail_messages', 
            x='churn', 
            data = df, 
            ax=ax[1])
sns.boxplot(y='total_day_calls', 
            x='churn', 
            data = df, 
            ax=ax[2])
sns.boxplot(y='total_eve_calls',
            x='churn',
            data = df,
            ax=ax[3])
sns.boxplot(y='total_night_calls',
            x='churn', 
            data = df, 
            ax=ax[4])

ax[0].set_title('Account Length')
ax[1].set_title('Number of Voicemail Messages')
ax[2].set_title('Total Day Calls')
ax[3].set_title('Total Evening Calls')
ax[4].set_title('Total Night Calls')
ax[5].axis('off')

fig.tight_layout()
# Die Boxplots der übrigen Integer-Variablen zeigen größtenteils ähnliche Verteilungen für Kund:innen
# mit und ohne Churn. Bei customer_service_calls ist dagegen ein deutlicher Anstieg der
# Abwanderungsrate ab vier Anrufen erkennbar. Deshalb habe ich diese Variable als relevanten Integer-
# Indikator gewählt und den Grenzwert bei vier Anrufen gesetzt.

#Bei number_vmail_messages ist zwar ein Unterschied zwischen den beiden Churn-Gruppen sichtbar.
#Viele Kund:innen mit Churn haben keine Voicemail-Nachrichten, während bei Kund:innen ohne Churn 
#höhere Werte häufiger vorkommen. Trotzdem lässt sich aus dem Boxplot kein eindeutiger Grenzwert
#ableiten, ab dem die Abwanderungswahrscheinlichkeit klar steigt. Deshalb eignet sich
#customer_service_calls besser als Integer-Indikator, da dort ab vier Anrufen ein deutlicher Anstieg
#der Churn-Rate zu erkennen ist.

# ======================================================================
# 4c) Fließkomma-Variable als Indikator und Grenzwert per logistischer Regression
# ======================================================================

# In[27]:
# Check ..._charge and ..._minutes columns
df.plot(kind='scatter', 
        x='total_day_minutes',
        y='total_day_charge',
        title='Day Minutes vs. Day Charge')

df.plot(kind='scatter', 
        x='total_eve_minutes',
        y='total_eve_charge',
        title='Evening Minutes vs. Evening Charge')

df.plot(kind='scatter', 
        x='total_night_minutes',
        y='total_night_charge',
        title='Night Minutes vs. Night Charge')
#lineare Abhängigkeit zwischen den Gesprächsminuten und den jeweiligen Kosten



# Identifying outliers in Day Minutes vs. Day Charge and deal with them
mask = df.loc[:,'total_day_minutes'] > 400
mask_day_minutes_and_charge = df.loc[mask,['total_day_minutes', 'total_day_charge', 'churn']] 
print(mask_day_minutes_and_charge, '\n')

# Calculate charge per minute
df.loc[:, 'day_charge_per_minute'] = (df.loc[:, 'total_day_charge'] / df.loc[:, 'total_day_minutes'])
day_charge_per_minute = df.loc[mask,['total_day_minutes', 'total_day_charge','day_charge_per_minute']] 
print(day_charge_per_minute, '\n')

# Calculate the typical charge per minute
day_charge_per_minute = df.loc[:,'day_charge_per_minute'].median()
print('typical day charge per minute: ',day_charge_per_minute, '\n')
# Die drei auffälligen Beobachtungen weisen deutlich niedrigere Gebühren pro Minute auf.
# Da die Charge-Spalten redundant zu den entsprechenden Minutes-Spalten sind,
# werden die auffälligen Kundenzeilen nicht entfernt.
#Um redundante Informationen zu vermeiden, konzentriere ich mich im weiteren Verlauf auf die Minutes-Variablen


#Die Charge-Spalten habe ich nicht weiter berücksichtigt, da sie linear mit den 
#entsprechenden Minutes-Spalten zusammenhängen und daher keine zusätzliche Information liefern
# Drop redundant column(s)
df = df.drop(['total_day_charge', 'total_eve_charge', 'total_night_charge'], axis=1)
df.head()

# In[28]:
# Boxplots of relevant float columns
fig, ax = plt.subplots(nrows=1, ncols=3, figsize=(18, 5))

sns.boxplot(
    y='total_day_minutes',
    x='churn',
    data=df,
    ax=ax[0])

sns.boxplot(
    y='total_eve_minutes',
    x='churn',
    data=df,
    ax=ax[1])

sns.boxplot(
    y='total_night_minutes',
    x='churn',
    data=df,
    ax=ax[2])
ax[0].set_title('Total Day Minutes')
ax[1].set_title('Total Evening Minutes')
ax[2].set_title('Total Night Minutes')
#Die Boxplots zeigen bei total_day_minutes den deutlichsten Unterschied zwischen churn = 0
#und churn = 1 , Abgewanderte Kund:innen weisen tendenziell höhere Gesprächsminuten am Tag auf

# In[29]:
## Pair plot of relevant variables
pairplot_cols = ['total_day_minutes','total_eve_minutes','total_night_minutes','churn']
df_pairplot = df.loc[:, pairplot_cols]
sns.pairplot(df_pairplot)

# In[30]:
# Correlation matrix
# Convert churn temporarily to numeric
df_pairplot.loc[:, 'churn'] = df_pairplot.loc[:, 'churn'].astype(int)
sns.heatmap(df_pairplot.corr(), annot=True);
#total_day_minutes weist mit 0,21 die stärkste positive Korrelation mit churn auf
#Die Zusammenhänge von total_eve_minutes und total_night_minutes mit der Abwanderung sind deutlich schwächer

# In[31]:
# Logistic regression
import statsmodels.formula.api as smf

# Define a logit model and fit it
df_model_churn = smf.logit(formula='churn ~ total_day_minutes', data=df_pairplot)
results = df_model_churn.fit()

# Check model summary
print(results.summary())

# Use the trained results to predict a given range and plot the S-curve
X = pd.Series(range(450))
X_df = pd.DataFrame(X)
X_df.columns = ['total_day_minutes']
p_y = results.predict(X_df)
p_y

# In[32]:
# Calculate treshold value and plot it as a vertical line in logistic regression plot
print(p_y[p_y >= 0.5].index[0])
fig, ax = plt.subplots()
ax.plot(p_y)
ax.set(xlabel='Total Day Minutes', ylabel='Probability of Churn', title='Logistic Regression: Churn vs. Total Day Minutes')
ax.vlines(x=p_y[p_y>=0.5].index[0], ymin=0, ymax=1, colors='red')

# Der Grenzwert liegt bei 351 Tagesminuten
# Ab diesem Wert beträgt die vorhergesagte Abwanderungswahrscheinlichkeit mindestens 50 %

# Identify customers to be contacted
mask = df.loc[:, 'total_day_minutes'] >= 351
customers_float = df.loc[mask,['phone_num', 'total_day_minutes','churn']]
customers_float

# In[33]:
# Der 50%-Grenzwert liegt bei 351 Tagesminuten.
# Für die Marketingkampagne wird ein niedrigerer Schwellenwert von 40 % gewählt,
# was 315 Tagesminuten entspricht.
# Dieser Wert ist auch im Vergleich zu den Churn-Raten beim international_plan
# (ca. 42 %) und bei vier Kundenservice-Anrufen (ca. 46 %) plausibel.

print(p_y[p_y >= 0.4].index[0])
fig, ax = plt.subplots()
ax.plot(p_y)
ax.set(xlabel='Total Day Minutes', ylabel='Probability of Churn', title='Logistic Regression: Churn vs. Total Day Minutes')
ax.vlines(x=p_y[p_y>=0.4].index[0], ymin=0, ymax=1, colors='red')


# Ab diesem Wert beträgt die vorhergesagte Abwanderungswahrscheinlichkeit mindestens 40 %
# Identify customers to be contacted
mask = (df.loc[:, 'total_day_minutes'] >= 315) & (df.loc[:, 'churn'] == 0)
customers_float = df.loc[mask,['phone_num', 'total_day_minutes','churn']]
customers_float

# ======================================================================
# 5) Visualisierung der Stadtgebiete und der drei ausgewählten Variablen
# ======================================================================

# In[36]:
# Column chart of urban areas
churn_city = pd.crosstab(index = df.loc[:,'churn'], 
                         columns = df.loc[:,'city'], 
                         normalize = 'columns')
churn_city = churn_city.iloc[1, :].sort_values(ascending = False)
fig, ax = plt.subplots(figsize=(12, 6))
churn_city.plot(kind='bar', title='Churn Rate by City', ax = ax)
ax.set( xlabel='City', ylabel='Churn Rate')
ax.axhline(y=churn_ratio.loc[1, 'count'], linestyle='--')
ax.set_yticklabels(['0%', '5%', '10%', '15%', '20%', '25%', '30%'])

# In[37]:
# Column chart of categorical data
international_plan_churn = pd.crosstab(index = df.loc[:,'churn'], 
                                       columns = df.loc[:, 'international_plan'], 
                                       normalize='columns')
international_plan_churn = international_plan_churn.loc[1, :]
fig, ax = plt.subplots(figsize=(12, 6))
international_plan_churn.plot(kind = 'bar', ax = ax,title ='Churn Rate by International Plan')
ax.set( xlabel='International plan', ylabel='Churn Rate')
ax.set_yticklabels(['0%', '5%', '10%', '15%', '20%', '25%', '30%', '35%','40%'])

# In[38]:
# Column chart of integer data
customer_service_calls_churn = pd.crosstab(index = df.loc[:,'churn']
                                           , columns = df.loc[:, 'customer_service_calls']
                                           , normalize='columns')
customer_service_calls_churn = customer_service_calls_churn.loc[1,:]
fig, ax = plt.subplots(figsize=(12, 6))
customer_service_calls_churn.plot(kind = 'bar', ax=ax, title='Churn Rate by Number of Customer Service Calls')
ax.set(xlabel='Number of Customer Service Calls',
        ylabel='Churn Rate')
ax.set_yticklabels(['0%', '20%', '40%', '60%', '80%', '100%'])
ax.annotate(text = 'Deutlischer Anschtieg ab 4 Anrufen',
            xy = (4, service_churn_ratio.loc[4]),
            xytext =(1, 0.63),
            arrowprops=dict(facecolor = 'black'))

# In[39]:
# Line plot for findings in logistic regression
fig, ax = plt.subplots(figsize=(10, 6))
ax.plot(p_y)
# 50% threshold
threshold_50 = p_y[p_y >= 0.5].index[0]
ax.vlines(x=threshold_50, ymin=0, ymax=1, colors='red')
# 40% threshold
threshold_40 = p_y[p_y >= 0.4].index[0]
ax.vlines(x=threshold_40, ymin=0, ymax=1, colors='black')
ax.set(
    xlabel='Total Day Minutes',
    ylabel='Probability of Churn',
    title='Churn Probability by Total Day Minutes')

# ======================================================================
# 6) Empfehlungen
# ======================================================================

# In[41]:
## Insights and recommendations from the dataset

# Die vier Stadtgebiete mit der höchsten Abwanderungsrate sind
# Jacksonville, Orlando1, Cape Coral und Orlando2.
# Diese Stadtgebiete sollten für die Plakatkampagne priorisiert werden.

# Kund:innen mit einem internationalen Tarif weisen eine deutlich höhere
# Abwanderungsrate auf und sollten gezielt angesprochen werden.

# Ab vier Kundenservice-Anrufen steigt die Abwanderungsrate deutlich an.
# Kund:innen mit mindestens vier Service-Anrufen sollten daher frühzeitig
# kontaktiert und gegebenenfalls mit Sonderkonditionen gebunden werden.

# Bei hohen total_day_minutes steigt die vorhergesagte Abwanderungswahrscheinlichkeit.
# Für die individuelle Marketingkampagne wird ein Entscheidungsschwellenwert
# von 40 % verwendet, was etwa 315 Tagesminuten entspricht.

# Insgesamt sollten besonders Kund:innen mit mehreren Risikomerkmalen
# priorisiert werden, um die individuelle Ansprache möglichst gezielt einzusetzen.

plt.show()
