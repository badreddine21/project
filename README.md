# Smart Business Dashboard

## Bachelor University Project for SMEs

A simple and powerful web application that helps small and medium companies understand their business data through interactive visualizations, data cleaning, and machine learning analysis.

---

## 📋 Features

### ✅ User Management
- **Boss Account**: Full access to all files and data
- **Department Accounts**: Access only to their own uploaded files
- Boss can leave comments on dashboards
- Departments can view boss comments

### ✅ Data Upload & Cleaning
- Upload CSV or Excel files
- **Automatic Data Cleaning:**
  - Remove duplicate rows
  - Handle missing values (numeric: fill with mean, text: fill with mode)
  - Convert date columns automatically
  - Detect outliers using IQR method
  - Display detailed cleaning summary

### ✅ Interactive Dashboard
- **Charts (Plotly):**
  - Bar Chart: Categories vs Total Value
  - Line Chart: Trend over time
  - Histogram: Distribution analysis
  - Scatter Plot: Correlation with regression line
  - Cluster Chart: KMeans grouping

### ✅ Machine Learning (Simple & Explainable)
- **Linear Regression**: Trend prediction
- **KMeans Clustering**: Group similar data
- **Correlation Analysis**: Find relationships between variables

### ✅ Insights Generation
- Automatic text insights that explain charts
- Plain English explanations like:
  - "Sales are increasing over time"
  - "Category A contributes 45% of total revenue"
  - "Strong positive correlation found between X and Y"

### ✅ File Comparison (Boss Only)
- Compare two datasets side by side
- Visual comparison charts
- Text-based difference explanations

### ✅ Comments System
- Boss can add comments to any dashboard
- Department users can read comments

### ✅ MySQL Database
- Professional database storage
- Secure data management
- Users, files, and comments in MySQL

---

## 🛠️ Technology Stack

- **Backend**: Python Flask
- **Database**: MySQL
- **Data Processing**: Pandas, NumPy
- **Machine Learning**: scikit-learn
- **Visualization**: Plotly
- **Frontend**: HTML, CSS, JavaScript

---

## 📁 Project Structure

```
app/
├── app.py              # Main Flask application
├── auth.py             # Authentication system
├── database.py         # MySQL database operations
├── dashboard.py        # Data cleaning & dashboard logic
├── compare.py          # File comparison system
├── models.py           # Machine learning models
├── init_db.py          # Database initialization script
├── requirements.txt    # Python dependencies
├── static/
│   ├── style.css      # Clean, modern CSS
│   └── dashboard.js   # Interactive JavaScript
└── templates/
    ├── login.html     # Login page
    └── index.html     # Dashboard page
```

---

## 🚀 Installation & Setup

### 1. Install MySQL
Make sure MySQL is installed and running on your system.

**macOS:**
```bash
brew install mysql
brew services start mysql
```

**Windows:** Download from [MySQL website](https://dev.mysql.com/downloads/installer/)

**Linux:**
```bash
sudo apt-get install mysql-server
sudo systemctl start mysql
```

### 2. Configure MySQL Credentials
Edit `database.py` and update the MySQL configuration:

```python
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',        # Your MySQL username
    'password': '',        # Your MySQL password
    'database': 'smart_dashboard'
}
```

### 3. Install Python Dependencies
```bash
cd app
pip install -r requirements.txt
```

### 4. Initialize Database
```bash
python init_db.py
```

This will:
- Create the `smart_dashboard` database
- Create tables: users, files, comments
- Insert default user accounts

### 5. Run the Application
```bash
python app.py
```

The application will start at `http://127.0.0.1:5000`

---

## 👥 Demo Accounts

### Boss Account
- **Username**: `boss`
- **Password**: `boss123`
- **Access**: All files, can compare files, can add comments

### Department Accounts

#### Sales Department
- **Username**: `sales`
- **Password**: `sales123`

#### Marketing Department
- **Username**: `marketing`
- **Password**: `marketing123`

#### Finance Department
- **Username**: `finance`
- **Password**: `finance123`

#### HR Department
- **Username**: `hr`
- **Password**: `hr123`

---

## 📊 How to Use

### 1. Login
- Open browser and go to `http://127.0.0.1:5000`
- Use one of the demo accounts to login

### 2. Upload Data
- Click on "Upload New File"
- Select a CSV or Excel file
- Wait for automatic data cleaning
- View cleaning summary

### 3. View Dashboard
- Click "View Dashboard" on any file
- See interactive charts
- Read AI-generated insights
- Explore ML analysis results

### 4. Compare Files (Boss Only)
- Click "Compare Files"
- Select two files
- View comparison charts and insights

### 5. Add Comments (Boss Only)
- View any dashboard
- Write a comment in the text box
- Department users can see these comments

---

## 📈 Data Cleaning Process

When you upload a file, the system automatically:

1. **Removes duplicate rows**
2. **Handles missing values:**
   - Numeric columns → filled with mean
   - Text columns → filled with most common value
3. **Converts date columns** to proper datetime format
4. **Detects outliers** using IQR (Interquartile Range) method
5. **Generates cleaning summary** showing what was fixed

---

## 🤖 Machine Learning Models

### Linear Regression
- Predicts trends and relationships
- Shows regression line on scatter plots
- Explains: "When X increases by 1, Y increases by..."

### KMeans Clustering
- Groups similar data points
- Creates 3-4 clusters automatically
- Explains: "Data grouped into X distinct clusters..."

### Correlation Analysis
- Finds relationships between numeric variables
- Identifies strong correlations (> 0.6)
- Explains: "Strong positive correlation found between X and Y"

---

## 🎯 Key Insights Generated

The system automatically generates insights like:

- **Trend Analysis**: "Sales are increasing over time (up 25%)"
- **Category Analysis**: "Category A contributes 45% of total revenue"
- **Distribution**: "Data shows right-skewed distribution with high outliers"
- **Correlation**: "Strong positive correlation (0.85) between Marketing Spend and Sales"
- **Clustering**: "Data grouped into 3 clusters based on Revenue and Profit"

---

## 📱 Responsive Design

- Clean and modern interface
- Works on desktop, tablet, and mobile
- Easy to understand and navigate
- No fancy, no old-fashioned - just right!

---

## 🔒 Security Notes

⚠️ **Important for Production:**
- Change `app.secret_key` in `app.py`
- Use a real database instead of JSON files
- Implement proper password hashing
- Add file upload validation
- Set up HTTPS

---

## 🐛 Troubleshooting

### Port Already in Use
If port 5000 is busy, change it in `app.py`:
```python
app.run(debug=True, port=5001)
```

### Module Not Found
Install missing packages:
```bash
pip install -r requirements.txt
```

### File Upload Error
- Check file size (max 16MB)
- Ensure file is CSV or Excel format
- Check file permissions

---

## 📝 Future Enhancements (Optional)

- [ ] Real database (SQLite/PostgreSQL)
- [ ] User registration system
- [ ] More ML models (Decision Trees, Random Forest)
- [ ] Export charts as images
- [ ] Email notifications
- [ ] API endpoints
- [ ] Multi-language support

---

## 🎓 Bachelor Project Information

**Project Type**: Web Application for Business Intelligence  
**Target Users**: Small and Medium Enterprises (SMEs)  
**Goal**: Make data analysis accessible and understandable for non-technical users  
**Key Achievement**: Combines data cleaning, visualization, and ML in one simple interface

---

## 📧 Support

For questions or issues, please refer to:
- Check the troubleshooting section
- Review the code comments
- Test with sample CSV files

---

## ⭐ Project Highlights

✨ **Real data cleaning** - not just dummy processing  
✨ **Explainable ML** - insights in plain English  
✨ **Interactive charts** - powered by Plotly  
✨ **Clean code** - easy to read and explain  
✨ **Role-based access** - Boss vs Department  
✨ **No database required** - uses JSON for simplicity  

---

## 📄 License

This is a university bachelor project. Free to use for educational purposes.

---

**Good luck with your presentation! 🎉**
