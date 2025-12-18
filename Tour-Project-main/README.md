# Tour-Project
<b>Calling All Open Source Contributors: Join Us in Shaping the Future of this Repository! Try Making Some Changes!</b> <br>
[Enhancement: Add A Section For Contributors on The Home Page ](https://github.com/Yash-srivastav16/Tour-Project/issues/10) <br>
[Enhancement: Separate Pages For Popular Packages ](https://github.com/Yash-srivastav16/Tour-Project/issues/9) <br><br>
DEMO-> https://yash-srivastav16.github.io/Tour-Project/
Tour &amp; Travel Project (Using HTML, CSS, JavaScript, Python, Flask, and MongoDB).

A full-stack web application for tour and travel booking with user authentication, contact form submission, and package browsing features.

**Tech Stack:**
- **Frontend:** HTML5, CSS3, JavaScript (Vanilla JS)
- **Backend:** Python with Flask framework
- **Database:** MongoDB
- **Authentication:** Session-based with bcrypt password hashing

The application includes user registration, login, protected routes, and contact form functionality.

## Setup Instructions

### Prerequisites
- Python 3.7 or higher
- MongoDB installed and running
- pip (Python package manager)

### Installation Steps

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd Tour-Project-main
   ```

2. **Create a virtual environment (recommended)**

   **For Windows PowerShell:**
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```
   
   **For Windows Command Prompt (CMD):**
   ```cmd
   python -m venv venv
   venv\Scripts\activate.bat
   ```
   
   **For Linux/Mac:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```
   
   **Note:** If you get an execution policy error on Windows PowerShell, run:
   ```powershell
   Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
   ```
   
   **Alternative:** If the existing `venv` folder is Linux-based (has `bin/` instead of `Scripts/`), you can either:
   - Delete it and create a new Windows venv using the commands above, OR
   - Use system Python directly (dependencies should already be installed)

3. **Install Python dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up MongoDB**
   - Make sure MongoDB is installed and running on your system
   - Default connection: `mongodb://localhost:27017/`
   - Database name: `tour_db` (will be created automatically if it doesn't exist)
   - Collections: `contact` and `users` (will be created automatically)
   - You can change the database name by setting `DB_NAME` in your `.env` file

5. **Configure environment variables (optional)**
   - Create a `.env` file in the project root (if needed):
   ```bash
   # On Linux/Mac
   touch .env
   
   # On Windows
   type nul > .env
   ```
   - Add the following variables to `.env` (optional, defaults are used if not set):
   ```env
   SECRET_KEY=your-secret-key-here
   MONGO_URI=mongodb://localhost:27017/
   DB_NAME=tour_db
   ```

## Running the Application

### Running Both Frontend and Backend

The Flask server serves both the **backend API** and **frontend** files. You only need to run one command:

**Windows:**
```bash
cd Tour-Project-main
python app.py
```

**Linux/Mac:**
```bash
cd Tour-Project-main
python3 app.py
```

**Or using virtual environment:**

**Windows PowerShell:**
```powershell
cd Tour-Project-main
.\venv\Scripts\Activate.ps1
python app.py
```

**Windows Command Prompt (CMD):**
```cmd
cd Tour-Project-main
venv\Scripts\activate.bat
python app.py
```

**Linux/Mac:**
```bash
cd Tour-Project-main
source venv/bin/activate
python app.py
```

**Note:** If the venv doesn't work on Windows (Linux-based venv), you can use system Python directly:
```powershell
cd Tour-Project-main
python app.py
```
(The dependencies are already installed in your system Python from earlier setup)

### Server Information

Once the server starts, you'll see:
```
==================================================
Tour & Travel Project Server Starting...
==================================================
Frontend: http://localhost:5000
API: http://localhost:5000/contact
Health Check: http://localhost:5000/health
==================================================
```

### Access the Application

- **Homepage (Protected - Login Required):** http://localhost:5000/
- **Login Page:** http://localhost:5000/login
- **Signup Page:** http://localhost:5000/signup
- **Health Check:** http://localhost:5000/health

### Stopping the Server

Press `Ctrl+C` in the terminal where the server is running.

**Note:** The Flask server serves both frontend (HTML/CSS/JS) and backend (API endpoints) on the same port (5000). No separate frontend server is needed.

### API Endpoints

**Public Endpoints:**
- `GET /login` - Login page
- `GET /signup` - Signup page
- `POST /api/signup` - User registration
- `POST /api/login` - User authentication
- `GET /health` - Health check endpoint to verify MongoDB connection

**Protected Endpoints (Require Login):**
- `GET /` - Homepage (protected route)
- `POST /contact` - Submit contact form data
- `POST /api/logout` - User logout

**Static Files:**
- `GET /css/<filename>` - CSS files
- `GET /js/<filename>` - JavaScript files
- `GET /images/<filename>` - Image files

### Project Structure
```
Tour-Project-main/
├── app.py              # Flask backend application (serves both frontend & backend)
├── requirements.txt    # Python dependencies
├── index.html          # Main homepage (protected route)
├── login.html          # User login page
├── signup.html         # User registration page
├── css/
│   └── style.css       # Main stylesheet
├── js/
│   └── script.js       # JavaScript for frontend interactions
├── images/             # Image assets
└── venv/               # Virtual environment (optional)
```

![alt text](https://github.com/Yash-srivastav16/Tour-Project/blob/main/screenshot/home.PNG?raw=true)

<h1><b>Other Screenshots of the Pages are.</b></h1>

![alt text](https://github.com/Yash-srivastav16/Tour-Project/blob/main/screenshot/adventure.PNG?raw=true)
![alt text](https://github.com/Yash-srivastav16/Tour-Project/blob/main/screenshot/package1.PNG?raw=true)
![alt text](https://github.com/Yash-srivastav16/Tour-Project/blob/main/screenshot/contact.PNG?raw=true)
![alt text](https://github.com/Yash-srivastav16/Tour-Project/blob/main/screenshot/database_contact.PNG?raw=true)
