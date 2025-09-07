import face_recognition
import cv2
import os
import glob
import numpy as np
import pandas as pd
import tkinter as tk
from tkinter import filedialog, messagebox
from tkinter import ttk
from PIL import Image, ImageTk
import shutil

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(BASE_DIR, "csvs", "user_list.csv")
IMAGES_DIR = os.path.join(BASE_DIR, "sampleImages")

class FaceRecognizer:
    def __init__(self):
        self.known_face_encodings = []
        self.known_face_names = []
        self.frame_resizing = 0.25
        os.makedirs(IMAGES_DIR, exist_ok=True)
        os.makedirs(os.path.dirname(CSV_PATH), exist_ok=True)

    def load_known_faces(self):
        self.known_face_encodings.clear()
        self.known_face_names.clear()
        
        image_files = glob.glob(os.path.join(IMAGES_DIR, "*.*"))

        for img_path in image_files:
            try:
                img = face_recognition.load_image_file(img_path)
                face_encodings = face_recognition.face_encodings(img)
                if face_encodings:
                    img_encoding = face_encodings[0]
                    basename = os.path.basename(img_path)
                    filename, _ = os.path.splitext(basename)
                    self.known_face_encodings.append(img_encoding)
                    self.known_face_names.append(filename)
                else:
                    print(f"Warning: No face found in {os.path.basename(img_path)}. Skipping.")
            except Exception as e:
                print(f"Error loading {img_path}: {e}")

    def recognize_faces_in_frame(self, frame):
        small_frame = cv2.resize(frame, (0, 0), fx=self.frame_resizing, fy=self.frame_resizing)
        rgb_small_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)

        face_locations = face_recognition.face_locations(rgb_small_frame)
        face_encodings = face_recognition.face_encodings(rgb_small_frame, face_locations)

        face_names = []
        for face_encoding in face_encodings:
            matches = face_recognition.compare_faces(self.known_face_encodings, face_encoding)
            name = "Unknown"

            if self.known_face_encodings:
                face_distances = face_recognition.face_distance(self.known_face_encodings, face_encoding)
                best_match_index = np.argmin(face_distances)
                if matches[best_match_index]:
                    name = self.known_face_names[best_match_index]
            face_names.append(name)

        face_locations = np.array(face_locations) / self.frame_resizing
        return face_locations.astype(int), face_names

class AttendanceApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Face Recognition Attendance System")
        self.root.configure(bg="#1e1e1e")
        
        self.face_recognizer = FaceRecognizer()
        self.df = self._load_dataframe()
        self.face_recognizer.load_known_faces()

        self.video_capture = None
        self.is_video_running = False
        self.detected_faces_this_session = set()

        self._setup_gui()

    def _load_dataframe(self):
        try:
            return pd.read_csv(CSV_PATH)
        except FileNotFoundError:
            df = pd.DataFrame(columns=["id", "name", "role", "attendance"])
            df.to_csv(CSV_PATH, index=False)
            return df

    def _save_dataframe(self):
        self.df.to_csv(CSV_PATH, index=False)

    def _setup_gui(self):
        button_frame = tk.Frame(self.root, bg="#1e1e1e")
        button_frame.pack(side=tk.LEFT, fill=tk.Y, padx=50, pady=20)

        buttons = {
            "Take Attendance": self.toggle_attendance_stream,
            "Check Attendance": self.show_attendance_list,
            "Add New User": self.add_user_window,
            "Exit": self.root.destroy
        }
        
        for text, command in buttons.items():
            button = tk.Button(
                button_frame, 
                text=text, 
                command=command, 
                font=("Arial", 12, "bold"),
                bg="#2c3e50",     
                fg="black",       
                activebackground="black", 
                activeforeground="#2c3e50", 
                relief=tk.FLAT,
                padx=10,
                pady=5,
                width=20
            )
            button.pack(pady=12)

    def toggle_attendance_stream(self):
        if self.is_video_running:
            self.stop_attendance_stream()
        else:
            self.start_attendance_stream()

    def start_attendance_stream(self):
        self.video_capture = cv2.VideoCapture(0)
        if not self.video_capture.isOpened():
            messagebox.showerror("Error", "Could not open webcam.")
            return
        
        self.is_video_running = True
        self.detected_faces_this_session.clear()
        self._update_frame()
        
    def _update_frame(self):
        if not self.is_video_running:
            return

        ret, frame = self.video_capture.read()
        if not ret:
            self.stop_attendance_stream()
            return
        face_locations, face_names = self.face_recognizer.recognize_faces_in_frame(frame)
        for (top, right, bottom, left), name in zip(face_locations, face_names):
            color = (0, 255, 0) if name != "Unknown" else (0, 0, 255)
            cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
            cv2.rectangle(frame, (left, bottom - 35), (right, bottom), color, cv2.FILLED)
            font = cv2.FONT_HERSHEY_DUPLEX
            cv2.putText(frame, name, (left + 6, bottom - 6), font, 1.0, (255, 255, 255), 1)

            if name == "Unknown":
                self.stop_attendance_stream()
                messagebox.showwarning("Unknown Detected", "Unknown face detected. Camera stopped.")
                return
            else:
                self.df.loc[self.df['id'] == name, 'attendance'] += 1
                self._save_dataframe()
                self.stop_attendance_stream()
                messagebox.showinfo("Attendance Marked", f"Attendance marked for {name}")
                return

        cv2.imshow('Attendance System', frame)

        if cv2.waitKey(1) & 0xFF == 27:  
            self.stop_attendance_stream()
        else:
            self.root.after(10, self._update_frame)

    def stop_attendance_stream(self):
        self.is_video_running = False
        if self.video_capture:
            self.video_capture.release()
        cv2.destroyAllWindows()

        if not self.detected_faces_this_session:
            return

        self.df.loc[self.df['id'].isin(self.detected_faces_this_session), 'attendance'] += 1
        self._save_dataframe()

    def add_user_window(self):
        form_window = tk.Toplevel(self.root)
        form_window.title("Add New User")
        form_window.configure(bg="#1e1e1e")

        tk.Label(form_window, text="Name:", bg="#1e1e1e", fg="white").grid(row=0, column=0, padx=10, pady=5)
        name_entry = tk.Entry(form_window)
        name_entry.grid(row=0, column=1, padx=10, pady=5)

        tk.Label(form_window, text="Role:", bg="#1e1e1e", fg="white").grid(row=1, column=0, padx=10, pady=5)
        role_var = tk.StringVar(value="Student")
        tk.Radiobutton(form_window, text="Teacher", variable=role_var, value="Teacher", bg="#1e1e1e", fg="white").grid(row=1, column=1, sticky='w')
        tk.Radiobutton(form_window, text="Student", variable=role_var, value="Student", bg="#1e1e1e", fg="white").grid(row=1, column=1, sticky='e')

        image_path_var = tk.StringVar()
        tk.Label(form_window, text="Image:", bg="#1e1e1e", fg="white").grid(row=2, column=0)
        tk.Entry(form_window, textvariable=image_path_var, state='readonly').grid(row=2, column=1, padx=10, pady=5)
        
        def browse_image():
            file_path = filedialog.askopenfilename(filetypes=[("Image files", "*.jpg *.jpeg *.png")])
            if file_path:
                image_path_var.set(file_path)
        
        tk.Button(form_window, text="Browse...", command=browse_image, bg="#2c3e50", fg="black", activebackground="white", activeforeground="#2c3e50").grid(row=2, column=2, padx=5)

        def submit():
            name = name_entry.get()
            role = role_var.get()
            image_path = image_path_var.get()

            if not all([name, role, image_path]):
                messagebox.showerror("Error", "All fields are required.")
                return

            new_id_num = (self.df['id'].str.replace('user', '').astype(int).max() + 1) if not self.df.empty else 1
            new_id = f"user{new_id_num}"
            
            _, ext = os.path.splitext(image_path)
            new_image_path = os.path.join(IMAGES_DIR, f"{new_id}{ext}")
            shutil.copy(image_path, new_image_path)
            
            new_row = pd.DataFrame([{ "id": new_id, "name": name, "role": role, "attendance": 0 }])
            self.df = pd.concat([self.df, new_row], ignore_index=True)
            self._save_dataframe()
            
            self.face_recognizer.load_known_faces()
            messagebox.showinfo("Success", "User added successfully.")
            form_window.destroy()

        tk.Button(form_window, text="Submit", command=submit, bg="#2c3e50", fg="black", activebackground="white", activeforeground="#2c3e50").grid(row=3, columnspan=3, pady=10)

    def show_attendance_list(self):
        list_window = tk.Toplevel(self.root)
        list_window.title("Attendance Records")
        list_window.configure(bg="#1e1e1e")
        
        cols = ["Name", "Role", "Attendance"]
        tree = ttk.Treeview(list_window, columns=cols, show='headings')
        for col in cols:
            tree.heading(col, text=col)
        
        self.df = self._load_dataframe()
        for _, row in self.df.iterrows():
            tree.insert("", "end", values=(row["name"], row["role"], row["attendance"]))
            
        tree.pack(expand=True, fill='both')

if __name__ == "__main__":
    root = tk.Tk()
    root.geometry("500x300")
    app = AttendanceApp(root)
    root.mainloop()