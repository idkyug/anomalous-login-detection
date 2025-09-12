Anomalous Login Detection
🌟 About the Project
This project, developed for the IntelliHack '25 hackathon, is an AI-powered system designed to detect anomalous login attempts in cloud environments. It utilizes a machine learning model (IsolationForest) to analyze user login data and identify suspicious behavior that deviates from the norm, such as a user logging in from an unusual location or at a strange time.

The system is built on a robust architecture consisting of:

A backend FastAPI service (api.py) to process data and serve real-time predictions.

A Streamlit front-end application (app.py) to provide a live feed and interactive dashboard for visualizing anomalies.

A machine learning pipeline (train.py) for training and deploying the anomaly detection model.

A local SQLite database (logins.db) for storing login records.

✨ Features
Real-time Anomaly Detection: The system continuously monitors login data and flags anomalous sessions as they occur.

Interactive Dashboard: A live Streamlit application visualizes login patterns, geographic data, and flagged anomalies.

Machine Learning Model: A trained IsolationForest model to accurately identify outliers in login data.

FastAPI Backend: A scalable API to handle data preprocessing and model predictions.

Database Integration: Utilizes an SQLite database for efficient storage and retrieval of login records.

🚀 Live Demo
The application is deployed and ready for use. You can access the live demo here:

https://anomalous-app-detection-hackathon.streamlit.app/

⚙️ Local Installation and Setup
To run this project on your local machine, follow these steps.

Prerequisites
Python 3.8 or higher

pip (Python package installer)

Steps
Clone the repository:

git clone [https://github.com/](https://github.com/)[your-username]/[your-repo-name].git
cd [your-repo-name]

Create a virtual environment (recommended):

python -m venv venv
# On Windows
venv\Scripts\activate
# On macOS/Linux
source venv/bin/activate

Install dependencies:

pip install -r requirements.txt

Create the SQLite Database:
The create_db.py script will create the necessary logins.db file from the provided CSV data.

python create_db.py

Train the Machine Learning Model:
The train.py script will train the IsolationForest model and save it as model.pkl.

python train.py

Run the FastAPI Backend:
Open a new terminal window and start the backend API.

uvicorn api:app --reload

(Note: If uvicorn is not found, it can be installed via pip install uvicorn).

Run the Streamlit Application:
Open another terminal window and run the front-end application.

streamlit run app.py

The Streamlit application should now be running in your web browser at http://localhost:8501.

🤝 Contributing
Contributions are welcome! If you'd like to improve this project, please follow these steps:

Fork the repository.

Create a new branch (git checkout -b feature/your-feature-name).

Make your changes and commit them (git commit -m 'Add a new feature').

Push to the branch (git push origin feature/your-feature-name).

Create a Pull Request.

🙏 Acknowledgements
IntelliHack '25 for hosting the hackathon.

The Streamlit and FastAPI teams for their incredible frameworks.

DDIT for supporting the project.

This project was developed by:

Poojan Javaiya

Esha Dedakiya

Rishi Kakkad

Yug Kalariya
