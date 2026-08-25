<img width="1423" height="807" alt="Screenshot 2026-08-25 at 6 35 38 AM" src="https://github.com/user-attachments/assets/eec112b6-3e45-47e3-a667-248672ee6482" />
<img width="1282" height="775" alt="Screenshot 2026-08-25 at 6 35 28 AM" src="https://github.com/user-attachments/assets/c9528d07-98de-400f-8c54-4534eb54fc67" />
<img width="1416" height="762" alt="newplot" src="https://github.com/user-attachments/assets/e6ef2b3c-842f-45b9-850e-1148b989ccb5" />
<img width="1416" height="762" alt="newplot-2" src="https://github.com/user-attachments/assets/8d55e8aa-8e52-4f16-bc6a-a7b9f820c84d" />
<img width="1416" height="762" alt="newplot-3" src="https://github.com/user-attachments/assets/31c34abf-e4ac-4971-8891-cabfecc6ba17" />
<img width="641" height="450" alt="newplot-4" src="https://github.com/user-attachments/assets/3ce09580-344a-419d-9c77-4cc1db9e7c58" />
<img width="1298" height="779" alt="Screenshot 2026-08-25 at 6 37 29 AM" src="https://github.com/user-attachments/assets/2b2a93e1-4cc1-4de7-8554-005bff06455d" />
<img width="1407" height="437" alt="Screenshot 2026-08-25 at 6 37 08 AM" src="https://github.com/user-attachments/assets/6d800b21-093d-46a0-beff-4a5ed948e1ea" />




# Logistics Shipment Tracking Dashboard

![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=Streamlit&logoColor=white)
![DuckDB](https://img.shields.io/badge/DuckDB-FFF000?style=for-the-badge&logo=duckdb&logoColor=black)
![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)

A high-performance, interactive web-based analytics dashboard engineered to monitor, visualize, and analyze shipment tracking data in real time. 

This application was developed to solve complex logistics monitoring challenges by leveraging an embedded analytical database engine for rapid queries and advanced geospatial visualization libraries to plot dynamic delivery routes and shipment checkpoints.

---

## 📑 Table of Contents
1. [Project Overview](#project-overview)
2. [Key Features](#key-features)
3. [Architecture & Tech Stack](#architecture--tech-stack)
4. [Prerequisites](#prerequisites)
5. [Local Setup & Installation](#local-setup--installation)
6. [Data Architecture](#data-architecture)
7. [Deployment](#deployment)
8. [Roadmap & Future Integrations](#roadmap--future-integrations)
9. [Author](#author)

---

## 🚀 Project Overview
Tracking logistics efficiently requires tools capable of processing spatial data and large datasets without noticeable latency. This dashboard achieves exactly that by utilizing an in-memory/embedded database engine rather than relying on heavy, network-bound database servers. The user interface allows operations managers and tracking agents to view granular shipment details, monitor transit statuses, and visualize coordinate data directly on interactive maps.

## ✨ Key Features
* **Interactive Geospatial Mapping:** Utilizes **PyDeck** and **Folium** to render high-performance, multi-layered maps. Users can view exact geographical pins, transit paths, and spatial distributions of shipments.
* **Embedded Analytics Engine:** Uses **DuckDB** as the backend data store. This allows for lightning-fast SQL aggregations directly on local datasets (CSV/Parquet) while seamlessly integrating with Pandas dataframes.
* **Streamlined UI/UX:** Built entirely with **Streamlit**, providing a clean, responsive, and intuitive interface with filtering and data-slicing capabilities.
* **Real-time Metrics:** Dashboard metrics update dynamically based on spatial and categorical filters applied by the user.

## 🛠 Architecture & Tech Stack
* **Core Language:** Python 3.10+
* **Frontend/Web Framework:** Streamlit
* **Database/Data Engine:** DuckDB
* **Data Manipulation:** Pandas, NumPy
* **Data Visualization:** PyDeck, Folium, Streamlit native charts

## 📋 Prerequisites
Before setting up the project locally, ensure you have the following installed on your machine:
* Python (3.10 or higher recommended)
* Git
* A terminal environment configured with **Zsh** (recommended for macOS users)

## 💻 Local Setup & Installation

Follow these steps to configure your local development environment. Terminal commands are formatted for **Zsh**.

1. **Clone the repository:**
   ```zsh
   git clone https://github.com/your-username/logistics-shipment-tracking.git
   cd logistics-shipment-tracking
   ```

2. **Create a virtual environment:**
   ```zsh
   python3 -m venv venv
   ```

3. **Activate the virtual environment:**
   ```zsh
   source venv/bin/activate
   ```

4. **Install required dependencies:**
   ```zsh
   pip install --upgrade pip
   pip install -r requirements.txt
   ```

5. **Initialize local environment variables (if applicable):**
   ```zsh
   touch .env
   # Add any necessary API keys (e.g., Mapbox tokens for PyDeck) to the .env file
   ```

6. **Run the application:**
   ```zsh
   streamlit run app.py
   ```
   The dashboard will automatically open in your default web browser at `http://localhost:8501`.

## 🗄 Data Architecture
The application handles logistics data through **DuckDB**, which queries the underlying shipment logs. 
* Data is loaded into DuckDB memory tables on application initialization.
* Spatial coordinates (Latitude/Longitude) are passed from DuckDB to PyDeck for 3D map rendering and to Folium for 2D interactive routing.
* The embedded nature of DuckDB ensures the Streamlit app remains stateless while still providing robust SQL querying capabilities.

## ☁️ Deployment
This application is optimized for deployment on **Streamlit Cloud**.
1. Ensure your `requirements.txt` is fully updated with all dependencies (including `duckdb`, `pydeck`, `folium`, and `streamlit`).
2. Push your `main` branch to GitHub.
3. Log into Streamlit Community Cloud, select "New App", and point it to the `app.py` file in this repository.

## 🗺 Roadmap & Future Integrations
* **Flight Booking Integration:** Active development is underway to create a dedicated section within the platform for booking flights. This module will natively interface with the existing dashboard, meaning any booked flights and cargo movements will immediately reflect as data changes and new tracking routes on the main logistics overview.
* **Predictive Delay Modeling:** Integration of machine learning models to forecast potential shipment delays based on historical transit times.

## 👤 Author
**Anthony Nii Addo Nartey**  
📧 Email: anthonynartey481@icloud.com  
