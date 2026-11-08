import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title='Coffee Shop Dashboard',
                   page_icon='☕',
                   layout='wide')
st.title('Coffee Shop Sales Dashboard')
st.write('Welcome To The Coffee Shop Sales Dashboard!')
st.markdown("An Overview of Sales Performance and Customer Ordering Patterns")

df= pd.read_csv('Coffe_sales.csv')

st.sidebar.title("☕ Coffee House")
st.sidebar.markdown("---")
st.sidebar.subheader("Dashboard Navigation")
page = st.sidebar.radio("Go To",["Overview","Product Analysis","Sales Patterns"])

st.sidebar.markdown("---")
st.sidebar.caption("Coffee Shop Sales Analysis")
df['Date'] = pd.to_datetime(df['Date'])
all_data = df.copy()
def reset_filters():
    st.session_state.date_filter = (
        all_data['Date'].min().date(),
        all_data['Date'].max().date()
    )

    st.session_state.product_filter = all_data['coffee_name'].unique().tolist()
st.sidebar.button(
    "Reset Filters",
    on_click=reset_filters
)
date_range = st.sidebar.date_input(
    "Select Date Range",
    value=(all_data['Date'].min().date(), all_data['Date'].max().date()),key="date_filter"
)

products_selection = st.sidebar.multiselect(
    "Select Coffee Product",
    options=all_data['coffee_name'].unique(),
    default=all_data['coffee_name'].unique(),key="product_filter"
)






current_revenue = 0
previous_revenue = 0
revenue_change = None
sales_change = None
average_change = None
if len(date_range) == 2:
    start_date, end_date = date_range

    # Current period
    df = all_data[
        all_data['Date'].dt.date.between(start_date, end_date)
    ]

    if products_selection:
        df = df[df['coffee_name'].isin(products_selection)]

    # Previous period
    period_length = (end_date - start_date).days + 1
    previous_end = start_date - pd.Timedelta(days=1)
    previous_start = previous_end - pd.Timedelta(days=period_length - 1)

    previous_data = all_data[
        all_data['Date'].dt.date.between(previous_start, previous_end)
    ]

    if products_selection:
        previous_data = previous_data[
            previous_data['coffee_name'].isin(products_selection)
        ]
   
  
    previous_revenue = previous_data['money'].sum()
    current_revenue = df['money'].sum()

    if previous_revenue != 0:
        revenue_change = (
            (current_revenue - previous_revenue) / previous_revenue
        ) * 100
    else:
        revenue_change = None
     
    previous_sales = len(previous_data)
    current_sales = len(df)

    if previous_sales != 0:
     sales_change = (
        (current_sales - previous_sales) / previous_sales
         ) * 100
    else:
      sales_change = None
    current_average = df['money'].mean()
    previous_average = previous_data['money'].mean()

    if previous_average != 0 and pd.notna(previous_average):
     average_change = (
        (current_average - previous_average) / previous_average
    ) * 100
    else:
     average_change = None
     csv = df.to_csv(index=False).encode('utf-8')

    st.sidebar.download_button(
    label="Download Filtered Data",
    data=csv,
    file_name="coffee_sales_filtered.csv",
    mime="text/csv"
)

time_analysis = (df.groupby(['Time_of_Day']).agg(Total_Revenue=('money','sum'),Sales_Frequency=('money','size')).reset_index())
weekend_analysis = (df.groupby('Weekday').agg(Total_Revenue=('money','sum'),Sales_Frequency=('money','size')).reset_index())
hourly_analysis = (df.groupby('hour_of_day')
                           .agg(Total_Revenue=('money','sum')
                                                         ,Sales_Frequency=('money','size')
                                                         ,Average_Revenue=('money', 'mean'))
                           .reset_index()
                           .sort_values('hour_of_day'))
if page == "Overview" :


      
 Total_Revenue = df['money'].sum()
 Total_Sales = len(df)
 Average_Sales = df["money"].mean()

 best_seller = df['coffee_name'].value_counts().idxmax()

 col1 ,col2 ,col3 ,col4 = st.columns([1,1,1,1.5])

 with col1:
    st.metric(
        "Total Revenue",
        f"${Total_Revenue:,.2f}",
        delta=f"{revenue_change:.2f}%" if revenue_change is not None else None
    )

 with col2:
    st.metric(
    "Sales Records",
    f"{Total_Sales:,}",
    delta=f"{sales_change:.2f}%" if sales_change is not None else None
)

 with col3:
    st.metric(
    "Average Revenue",
    f"${Average_Sales:,.2f}",
    delta=f"{average_change:.2f}%" if average_change is not None else None
)

 with col4:
    st.metric("Best Selling Coffee",best_seller)
 



 

 Monthly_Sales = (df.groupby(pd.Grouper(key='Date',freq='MS'))['money'].sum().reset_index())

 Monthly_Sales_fig = px.line(Monthly_Sales,x='Date',y='money',title="Monthly Revenue Trend",markers=True)



 time_analysis = (df.groupby(['Time_of_Day','coffee_name']).agg(Total_Revenue=('money','sum'),Sales_Frequency=('money','size')).reset_index())
 fig_time = px.bar(time_analysis,x='Time_of_Day',y='Total_Revenue',color='coffee_name',barmode='group',title='Coffee Revenue by Time of Day')

 col1, col2 = st.columns([1.5,1])
 with col1 :
    st.plotly_chart(Monthly_Sales_fig,use_container_width=True)
 with col2 :
    st.plotly_chart(fig_time,use_container_width=True)
 pass
elif page == "Sales Patterns":



 st.title("Sales Patterns")
 st.write("Explore when customers purchase coffee and how sales activity changes throughout the day.")

 peak_sales_hour = hourly_analysis.loc[hourly_analysis['Sales_Frequency'].idxmax(), 'hour_of_day']
 Peak_Reavenue_hour = hourly_analysis.loc[hourly_analysis['Total_Revenue'].idxmax(), 'hour_of_day']
 busiest_weekday = weekend_analysis.loc[weekend_analysis['Sales_Frequency'].idxmax(), 'Weekday']
 highest_avg_hour = hourly_analysis.loc[hourly_analysis['Average_Revenue'].idxmax(), 'hour_of_day']

 c1 ,c2 ,c3 ,c4 = st.columns(4)
 with c1:
        st.metric("Peak Sales Hour",f"{peak_sales_hour:00}")
 with c2:
        st.metric("Peak Revenue Hour",f"{Peak_Reavenue_hour:00}")
 with c3:
        st.metric("Busiest Day of the week",str(busiest_weekday))
 with c4:
        st.metric("Highest AVG Sale Hour",f"{highest_avg_hour:00}")

 colF,colT = st.columns(2)
 with colF :
        Sales_F_T_D = px.bar(time_analysis,x='Time_of_Day',y='Sales_Frequency',title='Sales Frequency by Time of Day',color='Time_of_Day')
        st.plotly_chart(Sales_F_T_D,use_container_width=True)
 with colT :
        Revnue_T_D = px.bar(time_analysis,x='Time_of_Day',y='Total_Revenue',title='Total Revenue by Time of Day',color='Time_of_Day')
        st.plotly_chart(Revnue_T_D,use_container_width=True)
 Order =  ['Mon','Tue','Wed','Thu','Fri','Sat','Sun']
    
 weekend_analysis['Weekday'] = pd.Categorical(weekend_analysis['Weekday'],categories=Order,ordered=True)
 weekend_analysis = weekend_analysis.sort_values('Weekday')
 st.subheader("Sales Performance by Weekday")
 colW1 ,colW2 = st.columns(2)
 with colW1 :
        Sf_by_Weekday = px.bar(weekend_analysis,x='Weekday',y='Sales_Frequency',title='Sales Frequency by Weekday')
        st.plotly_chart(Sf_by_Weekday,use_container_width=True)
 with colW2 :
        Tr_by_Weekday = px.bar(weekend_analysis,x="Weekday",y='Total_Revenue',title='Total Revenue by Weekday')
        st.plotly_chart(Tr_by_Weekday,use_container_width=True)

 colt1, colt2, colt3 = st.columns(3)


 with colt1 :
        t_H = px.line(hourly_analysis,x='hour_of_day',y='Total_Revenue',markers=True,title='Revenue by Hour')
        st.plotly_chart(t_H,use_container_width=True)
 with colt2 :
     f_H = px.line(hourly_analysis,x='hour_of_day',y='Sales_Frequency',markers=True,title='Sales Frequency by Hour')
     st.plotly_chart(f_H,use_container_width=True)
 with colt3 :
     arh= px.line(hourly_analysis,x='hour_of_day',y='Average_Revenue',markers=True,title='Average Reveune per Sales by hour')
     st.plotly_chart(arh,use_container_width=True)
 pass
elif page == "Product Analysis":

        





 product_analysis = (df.groupby('coffee_name').agg(Sales_Frequency=('money','size'),Total_Revenue=('money','sum')).reset_index())

 product_analysis['Average_Revenue_Per_Sales'] = product_analysis['Total_Revenue'] / product_analysis['Sales_Frequency']
 product_analysis['Revenue_Contribution_%'] = (product_analysis['Total_Revenue'] / product_analysis['Total_Revenue'].sum())*100

 time_of_day_order = ['Morning','Afternoon','Night']
 time_product_analysis = (df.groupby(['coffee_name','Time_of_Day']).size().reset_index(name='Sales_Frequency'))
 time_product_analysis['Time_of_Day'] = pd.Categorical(time_product_analysis['Time_of_Day'],categories=time_of_day_order,ordered=True)
 time_product_analysis = time_product_analysis.sort_values('Time_of_Day')

 fig_Frequency = px.bar(product_analysis.sort_values('Sales_Frequency'),x='Sales_Frequency',y='coffee_name',orientation='h',title='Coffee Sales Frequency',color='Sales_Frequency')

 fig_product_revenue = px.bar(product_analysis.sort_values('Total_Revenue'),x='Total_Revenue',y='coffee_name',orientation='h',title='Revenue by Coffee Product',color='Total_Revenue')

 fig_Average_Revenue_Per_Sales = px.bar(product_analysis.sort_values('Average_Revenue_Per_Sales',ascending=False),
                                      x='Average_Revenue_Per_Sales',y='coffee_name',title='Average Revenue by Product',color='Average_Revenue_Per_Sales')

 fig_Revenue_Contribution = px.pie(product_analysis,names='coffee_name',values='Total_Revenue',title='Revenue Contribution by Coffee',hole=0.4)

 fig_Revenue_Contribution.update_traces(
    textposition='inside',
    textinfo='percent+label',
    hovertemplate='%{label}<br>Revenue: %{value:,.2f}<br>Share: %{percent}<extra></extra>'
 )

 fig_time_product_analysis = px.density_heatmap(time_product_analysis,
                                               x='Time_of_Day',
                                               y='coffee_name',
                                               z='Sales_Frequency',
                                               text_auto=True,
                                               title='Coffee Popularity by Time of Day',
                                               color_continuous_scale='YlOrBr')

 st.subheader("Product Performance")

 col1, col2 = st.columns(2)

 with col1:
    st.plotly_chart(fig_Frequency,use_container_width=True)
 with col2:
    st.plotly_chart(fig_product_revenue,use_container_width=True)
 colA, colB = st.columns(2)
 with colA :

    st.plotly_chart(fig_Average_Revenue_Per_Sales,use_container_width=True)
 with colB :
    st.plotly_chart(fig_Revenue_Contribution,use_container_width=True)
 st.subheader("Product Popularity by Time of Day")
 fig_time_product_analysis.update_layout(
    coloraxis_colorbar_title="Sales Count"
 )
 st.plotly_chart(fig_time_product_analysis,use_container_width=True)
pass
