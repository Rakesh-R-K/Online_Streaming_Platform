import customtkinter as ctk
from tkinter import messagebox
import mysql.connector
from PIL import Image, ImageTk
import requests
from io import BytesIO
import os

# --- DATABASE CONNECTION ---
# !! IMPORTANT !!
# !! PUT YOUR MYSQL PASSWORD IN HERE !!
db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': 'Rakeshrk@1829', # <-- EDIT THIS
    'database': 'online_streaming_platform'
}

# --- GLOBAL APP STATE ---
# This dictionary will hold the logged-in user's info
current_user = {
    "user_id": None,
    "user_name": None,
    "user_email": None
}

# --- DATABASE HELPER FUNCTIONS ---

def get_db_connection():
    """Establishes and returns a database connection."""
    try:
        conn = mysql.connector.connect(**db_config)
        return conn
    except mysql.connector.Error as err:
        messagebox.showerror("Database Error", f"Failed to connect to database: {err}")
        return None

def call_procedure(proc_name, args=()):
    """A generic function to call a stored procedure."""
    conn = get_db_connection()
    if not conn:
        return None

    results = []
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.callproc(proc_name, args)
        
        # Stored procedures can return multiple result sets
        # We iterate over them to fetch all results
        for result in cursor.stored_results():
            results.extend(result.fetchall())
            
        conn.commit()
    except mysql.connector.Error as err:
        messagebox.showerror("Query Error", f"Failed to execute procedure '{proc_name}': {err}")
    finally:
        if conn.is_connected():
            cursor.close()
            conn.close()
    
    return results

def call_function(func_name, args=()):
    """A generic function to call a stored function and get its return value."""
    conn = get_db_connection()
    if not conn:
        return None
        
    result = None
    try:
        cursor = conn.cursor()
        # For functions, we must use SELECT
        query = f"SELECT {func_name}({','.join(['%s'] * len(args))})"
        cursor.execute(query, args)
        result = cursor.fetchone()[0] # Get the first column of the first row
    except mysql.connector.Error as err:
        messagebox.showerror("Query Error", f"Failed to execute function '{func_name}': {err}")
    finally:
        if conn.is_connected():
            cursor.close()
            conn.close()
            
    return result

def load_image_from_url(url, size):
    """Downloads an image from a URL, resizes it, and returns a CTkImage."""
    try:
        response = requests.get(url, timeout=5)
        response.raise_for_status() # Raise an error for bad responses
        img_data = response.content
        img = Image.open(BytesIO(img_data))
        return ctk.CTkImage(light_image=img, dark_image=img, size=size)
    except Exception as e:
        print(f"Image error: {e}")
        return None # Return None if image fails to load

def load_image_from_local(video_id, size):
    """Loads an image from the local 'assets' folder based on video_id."""
    # Check for .jpg, .png, and .jpeg
    for ext in ['.jpg', '.png', '.jpeg']:
        path = os.path.join('assets', f"{video_id}{ext}")
        if os.path.exists(path):
            try:
                img = Image.open(path)
                return ctk.CTkImage(light_image=img, dark_image=img, size=size)
            except Exception as e:
                print(f"Local image error: {e}")
                return None
    return None # Return None if no local file is found


# --- MAIN APPLICATION ---

class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("MyStream - DBMS Project")
        self.geometry("1100x720")
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        # Container for all frames (Login, MainApp)
        self.container = ctk.CTkFrame(self)
        self.container.pack(side="top", fill="both", expand=True)
        self.container.grid_rowconfigure(0, weight=1)
        self.container.grid_columnconfigure(0, weight=1)

        self.frames = {}
        
        # Initialize all frames
        for F in (LoginScreen, SignUpScreen, MainAppScreen):
            frame = F(self.container, self)
            self.frames[F.__name__] = frame
            frame.grid(row=0, column=0, sticky="nsew")

        # Start by showing the Login screen
        self.show_frame("LoginScreen")

    def show_frame(self, frame_name):
        """Raises a frame to the front."""
        frame = self.frames[frame_name]
        frame.tkraise()
        
        # If we are showing the MainAppScreen, tell it to refresh its data
        if frame_name == "MainAppScreen":
            frame.on_show()

# --- LOGIN SCREEN ---

class LoginScreen(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller

        frame = ctk.CTkFrame(self)
        frame.place(relx=0.5, rely=0.5, anchor="center")

        label = ctk.CTkLabel(frame, text="MyStream", font=ctk.CTkFont(size=24, weight="bold"))
        label.pack(pady=12, padx=10)

        self.email_entry = ctk.CTkEntry(frame, placeholder_text="Email", width=250)
        self.email_entry.pack(pady=12, padx=10)
        self.email_entry.insert(0, "rahul.t@example.com") # Pre-fill for testing

        self.pass_entry = ctk.CTkEntry(frame, placeholder_text="Password", show="*", width=250)
        self.pass_entry.pack(pady=12, padx=10)
        self.pass_entry.insert(0, "hashed_pass_1") # Pre-fill for testing

        login_button = ctk.CTkButton(frame, text="Login", command=self.attempt_login, width=250)
        login_button.pack(pady=12, padx=10)
        
        signup_button = ctk.CTkButton(frame, text="Sign Up", 
                                      command=lambda: controller.show_frame("SignUpScreen"),
                                      fg_color="transparent", border_width=1)
        signup_button.pack(pady=12, padx=10)

    def attempt_login(self):
        email = self.email_entry.get()
        password = self.pass_entry.get()
        
        if not email or not password:
            messagebox.showwarning("Login Failed", "Email and Password are required.")
            return

        # Call the sp_LoginUser procedure
        result = call_procedure("sp_LoginUser", (email, password))
        
        if result and len(result) == 1:
            # Login successful, save user info
            user_data = result[0]
            current_user["user_id"] = user_data["user_id"]
            current_user["user_name"] = user_data["user_name"]
            current_user["user_email"] = user_data["user_email"]
            
            messagebox.showinfo("Login Success", f"Welcome, {current_user['user_name']}!")
            # Switch to the main app screen
            self.controller.show_frame("MainAppScreen")
        else:
            messagebox.showerror("Login Failed", "Invalid email or password.")

# --- SIGNUP SCREEN ---

class SignUpScreen(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        
        frame = ctk.CTkFrame(self)
        frame.place(relx=0.5, rely=0.5, anchor="center")

        label = ctk.CTkLabel(frame, text="Create Account", font=ctk.CTkFont(size=24, weight="bold"))
        label.pack(pady=12, padx=10)

        self.name_entry = ctk.CTkEntry(frame, placeholder_text="Username", width=250)
        self.name_entry.pack(pady=12, padx=10)
        
        self.email_entry = ctk.CTkEntry(frame, placeholder_text="Email", width=250)
        self.email_entry.pack(pady=12, padx=10)

        self.pass_entry = ctk.CTkEntry(frame, placeholder_text="Password", show="*", width=250)
        self.pass_entry.pack(pady=12, padx=10)
        
        self.age_entry = ctk.CTkEntry(frame, placeholder_text="Age", width=250)
        self.age_entry.pack(pady=12, padx=10)

        signup_button = ctk.CTkButton(frame, text="Sign Up", command=self.attempt_signup, width=250)
        signup_button.pack(pady=12, padx=10)
        
        back_button = ctk.CTkButton(frame, text="Back to Login", 
                                      command=lambda: controller.show_frame("LoginScreen"),
                                      fg_color="transparent", border_width=1)
        back_button.pack(pady=12, padx=10)
        
    def attempt_signup(self):
        name = self.name_entry.get()
        email = self.email_entry.get()
        password = self.pass_entry.get()
        age = self.age_entry.get()
        
        if not name or not email or not password or not age:
            messagebox.showwarning("Sign Up Failed", "All fields are required.")
            return
            
        try:
            age_int = int(age)
        except ValueError:
            messagebox.showwarning("Sign Up Failed", "Age must be a number.")
            return

        # Call the sp_UserSignUp procedure
        call_procedure("sp_UserSignUp", (name, email, password, age_int))
        
        messagebox.showinfo("Success", "Account created successfully! You now have a 30-day trial. Please log in.")
        self.controller.show_frame("LoginScreen")

# --- MAIN APPLICATION SCREEN ---

class MainAppScreen(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        
        # Configure grid
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

        # --- Sidebar ---
        self.sidebar_frame = ctk.CTkFrame(self, width=200, corner_radius=0)
        self.sidebar_frame.grid(row=0, column=0, sticky="nsw")
        
        label = ctk.CTkLabel(self.sidebar_frame, text="MyStream", font=ctk.CTkFont(size=20, weight="bold"))
        label.pack(pady=20, padx=20)

        self.home_button = ctk.CTkButton(self.sidebar_frame, text="Home / Browse", command=self.show_home_frame)
        self.home_button.pack(pady=10, padx=20, fill="x")

        self.profile_button = ctk.CTkButton(self.sidebar_frame, text="My Profile", command=self.show_profile_frame)
        self.profile_button.pack(pady=10, padx=20, fill="x")
        
        self.reports_button = ctk.CTkButton(self.sidebar_frame, text="Reports", command=self.show_reports_frame)
        self.reports_button.pack(pady=10, padx=20, fill="x")

        self.logout_button = ctk.CTkButton(self.sidebar_frame, text="Logout", 
                                           command=self.logout, fg_color="transparent", border_width=1)
        self.logout_button.pack(pady=20, padx=20, fill="x", side="bottom")

        # --- Content Area ---
        self.content_area = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.content_area.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
        self.content_area.grid_rowconfigure(0, weight=1)
        self.content_area.grid_columnconfigure(0, weight=1)

        # --- Home/Browse Frame ---
        self.home_frame = ctk.CTkFrame(self.content_area, fg_color="transparent")
        self.home_frame.grid(row=0, column=0, sticky="nsew")
        
        title_label = ctk.CTkLabel(self.home_frame, text="Browse All Content", font=ctk.CTkFont(size=24, weight="bold"))
        title_label.pack(anchor="w", pady=10)
        
        self.scrollable_frame = ctk.CTkScrollableFrame(self.home_frame)
        self.scrollable_frame.pack(fill="both", expand=True)
        self.scrollable_frame.grid_columnconfigure((0, 1, 2, 3), weight=1) # 4 columns
        
        self.video_widgets = [] # To keep track of widgets to destroy on refresh

        # --- Profile Frame ---
        self.profile_frame = ctk.CTkFrame(self.content_area, fg_color="transparent")
        self.profile_frame.grid(row=0, column=0, sticky="nsew")
        
        profile_title = ctk.CTkLabel(self.profile_frame, text="My Profile", font=ctk.CTkFont(size=24, weight="bold"))
        profile_title.pack(anchor="w", pady=10)
        
        self.profile_name_label = ctk.CTkLabel(self.profile_frame, text="Name: ", font=ctk.CTkFont(size=16))
        self.profile_name_label.pack(anchor="w", pady=5)
        
        self.profile_email_label = ctk.CTkLabel(self.profile_frame, text="Email: ", font=ctk.CTkFont(size=16))
        self.profile_email_label.pack(anchor="w", pady=5)
        
        self.profile_status_label = ctk.CTkLabel(self.profile_frame, text="Status: ", font=ctk.CTkFont(size=16, weight="bold"))
        self.profile_status_label.pack(anchor="w", pady=20)
        
        # --- Update Username section ---
        update_frame = ctk.CTkFrame(self.profile_frame)
        update_frame.pack(anchor="w", pady=20, fill="x")
        
        update_label = ctk.CTkLabel(update_frame, text="Update Your Username")
        update_label.pack(anchor="w", pady=(0, 5))
        
        self.username_entry = ctk.CTkEntry(update_frame, placeholder_text="New username", width=250)
        self.username_entry.pack(side="left", padx=(0, 10))
        
        self.update_button = ctk.CTkButton(update_frame, text="Update", command=self.update_username)
        self.update_button.pack(side="left")
        
        # --- Reports Frame ---
        self.reports_frame = ctk.CTkFrame(self.content_area, fg_color="transparent")
        self.reports_frame.grid(row=0, column=0, sticky="nsew")
        self.reports_frame.grid_rowconfigure(1, weight=1)
        self.reports_frame.grid_columnconfigure(0, weight=1)

        reports_title = ctk.CTkLabel(self.reports_frame, text="Database Reports", font=ctk.CTkFont(size=24, weight="bold"))
        reports_title.grid(row=0, column=0, columnspan=2, sticky="w", pady=10)
        
        # Reports content area
        reports_content_frame = ctk.CTkFrame(self.reports_frame)
        reports_content_frame.grid(row=1, column=0, columnspan=2, sticky="nsew")
        reports_content_frame.grid_columnconfigure(0, weight=1)
        reports_content_frame.grid_rowconfigure(0, weight=1)
        
        # Reports UI
        self.reports_tabview = ctk.CTkTabview(reports_content_frame)
        self.reports_tabview.pack(fill="both", expand=True, padx=10, pady=10)
        
        self.tab_join = self.reports_tabview.add("Join Query")
        self.tab_agg = self.reports_tabview.add("Aggregate Query")
        self.tab_nested = self.reports_tabview.add("Nested Query")
        
        self.setup_join_tab()
        self.setup_agg_tab()
        self.setup_nested_tab()

        # Start on the home frame
        self.show_home_frame()

    def on_show(self):
        """Called when the MainAppScreen is raised to the front."""
        # Refresh the home frame by default
        self.show_home_frame()
        # Also refresh the profile data
        self.load_profile_data()

    def select_frame(self, frame_to_show):
        """Helper to manage which content frame is visible."""
        self.home_frame.grid_forget()
        self.profile_frame.grid_forget()
        self.reports_frame.grid_forget()
        
        frame_to_show.grid(row=0, column=0, sticky="nsew")
    
    # --- Home/Browse Frame Logic ---
    def show_home_frame(self):
        self.select_frame(self.home_frame)
        self.load_videos()

    def load_videos(self):
        """Fetches videos from DB and displays them."""
        # Clear existing video widgets
        for widget in self.video_widgets:
            widget.destroy()
        self.video_widgets = []

        videos = call_procedure("sp_GetAllVideos")
        if videos is None:
            no_videos_label = ctk.CTkLabel(self.scrollable_frame, text="Could not load videos.")
            no_videos_label.grid(row=0, column=0)
            self.video_widgets.append(no_videos_label)
            return

        for i, video in enumerate(videos):
            row = i // 4
            col = i % 4
            
            # --- Video Card ---
            card = ctk.CTkFrame(self.scrollable_frame)
            card.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")
            
            # Try to load local image first, then fall back to URL
            img_size = (200, 300)
            img = load_image_from_local(video['video_id'], img_size)
            if img is None:
                # Fallback to online placeholder
                img = load_image_from_url(f"https://placehold.co/200x300/2d2d2d/ffffff?text={video['video_title'].replace(' ', '+')}", img_size)
            
            if img:
                img_label = ctk.CTkLabel(card, image=img, text="")
                img_label.pack()
            else:
                # Fallback if internet is off
                title_label = ctk.CTkLabel(card, text=video['video_title'], font=ctk.CTkFont(size=18, weight="bold"))
                title_label.pack(pady=(10, 0))

            rating_label = ctk.CTkLabel(card, text=f"⭐ {video['average_rating']:.1f}", font=ctk.CTkFont(size=14))
            rating_label.pack(pady=5)
            
            details_button = ctk.CTkButton(card, text="Details", 
                                             command=lambda v=video: self.show_video_details(v))
            details_button.pack(pady=10, padx=10, fill="x")
            
            self.video_widgets.append(card)

    def show_video_details(self, video):
        """Shows a Toplevel window with video details and reviews."""
        
        # Create a new Toplevel (pop-up) window
        details_window = ctk.CTkToplevel(self)
        details_window.title(f"Details: {video['video_title']}")
        details_window.geometry("600x700")
        details_window.transient(self) # Keep it on top
        
        details_window.grid_columnconfigure(0, weight=1)
        details_window.grid_rowconfigure(1, weight=1)
        
        # --- Top Frame: Details & Rating ---
        top_frame = ctk.CTkFrame(details_window)
        top_frame.grid(row=0, column=0, sticky="new", padx=15, pady=15)
        top_frame.grid_columnconfigure(1, weight=1)

        title = ctk.CTkLabel(top_frame, text=video['video_title'], font=ctk.CTkFont(size=20, weight="bold"))
        title.grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 10))

        desc = ctk.CTkLabel(top_frame, text=video['video_desc'], wraplength=550, justify="left")
        desc.grid(row=1, column=0, columnspan=2, sticky="w", pady=(0, 15))

        # --- Submit Rating ---
        rate_label = ctk.CTkLabel(top_frame, text="Submit Your Rating (1-5):")
        rate_label.grid(row=2, column=0, padx=(0, 10))
        
        rating_var = ctk.StringVar(value="5")
        rating_menu = ctk.CTkOptionMenu(top_frame, variable=rating_var, values=["1", "2", "3", "4", "5"])
        rating_menu.grid(row=2, column=1, sticky="w")
        
        comment_label = ctk.CTkLabel(top_frame, text="Comment:")
        comment_label.grid(row=3, column=0, sticky="w", pady=(10, 0))
        
        comment_entry = ctk.CTkEntry(top_frame, placeholder_text="Write a review...", width=400)
        comment_entry.grid(row=3, column=1, sticky="w", pady=(10, 0))
        
        submit_button = ctk.CTkButton(top_frame, text="Submit Review",
                                      command=lambda: self.submit_review(
                                          video['video_id'],
                                          rating_var.get(),
                                          comment_entry.get(),
                                          details_window # Pass window to refresh
                                      ))
        submit_button.grid(row=4, column=1, sticky="w", pady=10)
        
        # --- Bottom Frame: Reviews ---
        bottom_frame = ctk.CTkFrame(details_window, fg_color="transparent")
        bottom_frame.grid(row=1, column=0, sticky="nsew", padx=15, pady=(0, 15))
        bottom_frame.grid_rowconfigure(1, weight=1)
        bottom_frame.grid_columnconfigure(0, weight=1)

        reviews_title = ctk.CTkLabel(bottom_frame, text="User Reviews", font=ctk.CTkFont(size=18, weight="bold"))
        reviews_title.grid(row=0, column=0, sticky="w")
        
        self.reviews_frame = ctk.CTkScrollableFrame(bottom_frame)
        self.reviews_frame.grid(row=1, column=0, sticky="nsew", pady=(10, 0))
        self.reviews_frame.grid_columnconfigure(0, weight=1)
        
        # Load the reviews
        self.load_reviews(video['video_id'], details_window)

    def submit_review(self, video_id, rating, comment, window):
        """Calls sp_RecordInteraction and refreshes."""
        try:
            rating_int = int(rating)
            if not 1 <= rating_int <= 5:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Rating must be a number from 1 to 5.", parent=window)
            return
            
        if not comment:
            messagebox.showerror("Error", "Comment cannot be empty.", parent=window)
            return

        # Call procedure (p_user_id, p_video_id, p_liked, p_comment, p_rating)
        # We can set liked to None (or 0) as rating is the main part
        call_procedure("sp_RecordInteraction", (
            current_user["user_id"],
            video_id,
            None, # p_liked
            comment,
            rating_int
        ))
        
        messagebox.showinfo("Success", "Your review has been submitted!", parent=window)
        
        # This is CRITICAL:
        # The trigger 'tr_UpdateAverageRating' has fired.
        # We must now refresh the main home screen to show the new average rating.
        self.load_videos()
        
        # We also refresh the reviews on the popup window
        self.load_reviews(video_id, window)

    def load_reviews(self, video_id, window):
        """Fetches and displays reviews for a video."""
        
        # Clear old reviews
        for widget in self.reviews_frame.winfo_children():
            widget.destroy()
            
        reviews = call_procedure("sp_GetReviewsForVideo", (video_id,))
        
        if not reviews:
            no_reviews = ctk.CTkLabel(self.reviews_frame, text="No reviews yet for this video.")
            no_reviews.pack(anchor="w")
            return
            
        for review in reviews:
            review_card = ctk.CTkFrame(self.reviews_frame, fg_color="gray20")
            review_card.pack(fill="x", expand=True, pady=5)
            review_card.grid_columnconfigure(1, weight=1)
            
            rating = ctk.CTkLabel(review_card, text=f"⭐ {review['rating']}", font=ctk.CTkFont(weight="bold"))
            rating.grid(row=0, column=0, padx=10, pady=10)
            
            comment = ctk.CTkLabel(review_card, text=f"\"{review['comment']}\"")
            comment.grid(row=0, column=1, sticky="w", padx=10)
            
            author = ctk.CTkLabel(review_card, text=f"- {review['user_name']}", text_color="gray60")
            author.grid(row=1, column=1, sticky="w", padx=10, pady=(0, 10))
            
            # If this review was written by the currently logged-in user,
            # show a delete button.
            if review['user_id'] == current_user['user_id']:
                delete_btn = ctk.CTkButton(review_card, text="Delete", 
                                           command=lambda r_id=review['interaction_id'], v_id=video['video_id'], w=window: self.delete_review(r_id, v_id, w),
                                           fg_color="red")
                delete_btn.grid(row=0, column=2, rowspan=2, padx=10)

    def delete_review(self, interaction_id, video_id, window):
        """Calls sp_DeleteReview and refreshes."""
        
        if not messagebox.askyesno("Confirm Delete", "Are you sure you want to delete your review?", parent=window):
            return
            
        # Call the secure delete procedure
        call_procedure("sp_DeleteReview", (
            interaction_id,
            current_user["user_id"] # Pass current user ID for security check
        ))
        
        messagebox.showinfo("Success", "Your review has been deleted.", parent=window)
        
        # Refresh the home screen (to update avg rating)
        self.load_videos()
        # Refresh the reviews on the popup
        self.load_reviews(video_id, window)
        
    # --- Profile Frame Logic ---
    def show_profile_frame(self):
        self.select_frame(self.profile_frame)
        self.load_profile_data()

    def load_profile_data(self):
        """Fetches user data and subscription status."""
        self.profile_name_label.configure(text=f"Name: {current_user['user_name']}")
        self.profile_email_label.configure(text=f"Email: {current_user['user_email']}")
        
        # Call the function
        status = call_function("fn_GetUserSubscriptionStatus", (current_user["user_id"],))
        
        if status:
            self.profile_status_label.configure(text=f"Status: {status}")
        else:
            self.profile_status_label.configure(text="Status: Error loading status.")

    def update_username(self):
        """Calls sp_UpdateUsername."""
        new_name = self.username_entry.get()
        if not new_name:
            messagebox.showwarning("Error", "New username cannot be empty.")
            return
            
        # Call the update procedure
        call_procedure("sp_UpdateUsername", (current_user["user_id"], new_name))
        
        # Update the global state and refresh
        current_user["user_name"] = new_name
        self.load_profile_data()
        self.username_entry.delete(0, 'end')
        messagebox.showinfo("Success", "Your username has been updated!")

    # --- Reports Frame Logic ---
    def show_reports_frame(self):
        self.select_frame(self.reports_frame)

    def setup_join_tab(self):
        """Builds the UI for the 'Join Query' report."""
        frame = self.tab_join
        frame.grid_columnconfigure(0, weight=1)
        frame.grid_rowconfigure(2, weight=1)

        label = ctk.CTkLabel(frame, text="Report: Videos by Genre (Demonstrates JOIN)", font=ctk.CTkFont(size=16))
        label.grid(row=0, column=0, columnspan=2, sticky="w", padx=10, pady=10)
        
        controls = ctk.CTkFrame(frame, fg_color="transparent")
        controls.grid(row=1, column=0, sticky="ew", padx=10)
        
        self.genre_entry = ctk.CTkEntry(controls, placeholder_text="Enter Genre (e.g., Action)")
        self.genre_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        
        run_btn = ctk.CTkButton(controls, text="Run Report", command=self.run_join_report)
        run_btn.pack(side="left")
        
        self.join_results_box = ctk.CTkTextbox(frame, wrap="word", state="disabled")
        self.join_results_box.grid(row=2, column=0, columnspan=2, sticky="nsew", padx=10, pady=10)
        
    def run_join_report(self):
        genre = self.genre_entry.get()
        if not genre:
            messagebox.showwarning("Error", "Please enter a genre name.")
            return
            
        results = call_procedure("sp_Report_Join_Agg", ('by_genre', genre))
        self.display_report_results(self.join_results_box, f"Showing results for genre: '{genre}'", results)

    def setup_agg_tab(self):
        """Builds the UI for the 'Aggregate Query' report."""
        frame = self.tab_agg
        frame.grid_columnconfigure(0, weight=1)
        frame.grid_rowconfigure(1, weight=1)

        label = ctk.CTkLabel(frame, text="Report: Top 5 Rated Videos (Demonstrates AGGREGATE)", font=ctk.CTkFont(size=16))
        label.grid(row=0, column=0, sticky="w", padx=10, pady=10)
        
        run_btn = ctk.CTkButton(frame, text="Run Top 5 Report", command=self.run_agg_report)
        run_btn.grid(row=0, column=1, padx=10, pady=10)
        
        self.agg_results_box = ctk.CTkTextbox(frame, wrap="word", state="disabled")
        self.agg_results_box.grid(row=1, column=0, columnspan=2, sticky="nsew", padx=10, pady=10)
        
    def run_agg_report(self):
        results = call_procedure("sp_Report_Join_Agg", ('top_rated', None))
        self.display_report_results(self.agg_results_box, "Showing Top 5 Rated Videos", results)

    def setup_nested_tab(self):
        """Builds the UI for the 'Nested Query' report."""
        frame = self.tab_nested
        frame.grid_columnconfigure(0, weight=1)
        frame.grid_rowconfigure(2, weight=1)

        label = ctk.CTkLabel(frame, text="Report: Users Who Rated a Video (Demonstrates NESTED)", font=ctk.CTkFont(size=16))
        label.grid(row=0, column=0, columnspan=2, sticky="w", padx=10, pady=10)
        
        controls = ctk.CTkFrame(frame, fg_color="transparent")
        controls.grid(row=1, column=0, sticky="ew", padx=10)
        
        self.nested_entry = ctk.CTkEntry(controls, placeholder_text="Enter Video Title (e.g., Inception)")
        self.nested_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        
        run_btn = ctk.CTkButton(controls, text="Run Report", command=self.run_nested_report)
        run_btn.pack(side="left")
        
        self.nested_results_box = ctk.CTkTextbox(frame, wrap="word", state="disabled")
        self.nested_results_box.grid(row=2, column=0, columnspan=2, sticky="nsew", padx=10, pady=10)

    def run_nested_report(self):
        title = self.nested_entry.get()
        if not title:
            messagebox.showwarning("Error", "Please enter a video title.")
            return
            
        results = call_procedure("sp_Report_Nested", (title,))
        self.display_report_results(self.nested_results_box, f"Showing users who rated: '{title}'", results)

    def display_report_results(self, text_box, title, results):
        """Helper to format and display report results in a textbox."""
        text_box.configure(state="normal") # Enable editing
        text_box.delete("1.0", "end")
        
        text_box.insert("end", f"{title}\n")
        text_box.insert("end", "=" * 40 + "\n\n")
        
        if not results:
            text_box.insert("end", "No results found.")
        else:
            # Get headers from the first result
            headers = results[0].keys()
            text_box.insert("end", f"{' | '.join(headers)}\n")
            text_box.insert("end", "-" * 60 + "\n")
            
            # Add rows
            for row in results:
                text_box.insert("end", f"{' | '.join(str(v) for v in row.values())}\n")
                
        text_box.configure(state="disabled") # Disable editing

    # --- Logout ---
    def logout(self):
        """Logs the user out and returns to the Login screen."""
        if messagebox.askyesno("Logout", "Are you sure you want to logout?"):
            # Clear the global user state
            current_user["user_id"] = None
            current_user["user_name"] = None
            current_user["user_email"] = None
            
            # Clear login fields (optional)
            login_frame = self.controller.frames["LoginScreen"]
            login_frame.email_entry.delete(0, 'end')
            login_frame.pass_entry.delete(0, 'end')
            
            self.controller.show_frame("LoginScreen")


# --- RUN THE APP ---
if __name__ == "__main__":
    app = App()
    app.mainloop()