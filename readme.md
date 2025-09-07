# Face Recognition Attendance System

A desktop application built with Python that leverages real-time facial recognition to automate the process of taking attendance.  
The system uses a live video feed to detect and identify registered individuals and records their attendance in a CSV file.  

The application features a simple graphical user interface (GUI) built with Tkinter for easy management of users and attendance records.


---

## ✨ Features

- **Real-Time Face Recognition**  
  Uses a webcam or CCTV feed to detect and identify faces in real-time.

- **Automated Attendance Marking**  
  Automatically increments the attendance count for recognized individuals.

- **User Management**  
  - **Add New Users**: A simple form to register new users by providing their name, role, and a clear photo.  
  - The system automatically encodes the new user's face and adds them to the known faces database.  
  - **View Attendance**: A scrollable list to easily check the current attendance status of all registered users.  

- **Data Persistence**  
  All user information and attendance records are stored locally in CSV files for easy access and management.

---

## 🛠️ Technologies Used

- **Language:** Python 3  
- **Core Libraries:**  
  - [OpenCV (opencv-python)](https://opencv.org/) → Capturing and processing video feed  
  - [face_recognition](https://github.com/ageitgey/face_recognition) → Facial detection, encoding, and comparison logic (built on top of dlib)  
  - [Pandas](https://pandas.pydata.org/) → Managing user data and attendance records  
  - [Tkinter](https://docs.python.org/3/library/tkinter.html) → GUI  
  - [Pillow (PIL)](https://pillow.readthedocs.io/en/stable/) → Handling images in GUI  

---

## ⚙️ Setup and Installation

### 1. Prerequisites
- Python 3.6+  
- [CMake](https://cmake.org/) (required to install **dlib**)  
- A C++ compiler (e.g., GCC, MSVC)  

> ⚠️ The `face_recognition` library depends on **dlib**, which requires compilation.  
> Please follow the official installation guide: [face_recognition Installation Guide](https://github.com/ageitgey/face_recognition#installation)  

---

### 2. Clone the Repository

git clone https://github.com/akat-m/.git cd <your-repo-name> 