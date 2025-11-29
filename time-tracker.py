import tkinter as tk
import time
import json
import os
import tkinter.messagebox # Added for confirmation dialog
from datetime import timedelta, date, datetime

class TimeTrackerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Time Tracker")
        # Increase height to accommodate the heatmap and new total time label
        self.root.geometry("350x650")
        self.root.resizable(False, False)
        self.root.configure(bg="#f0f0f0")

        # State variables
        self.running = False
        self.start_timestamp = None
        self.today_date_str = self.get_today_str() # Store today's date string
        self.total_accumulated_seconds = 0.0
        self.data_file = "time_log.json"
        self.daily_history = {} # Stores 14 days of data for the heatmap
        self.grand_total_seconds = 0.0 # New variable for the grand total
        
        # Styles
        self.bg_color = "#f0f0f0"
        self.accent_color = "#3498db" # Blue
        self.text_color = "#2c3e50"
        self.font_main = ("Helvetica", 30, "bold") # used by current time of session 
        self.font_sub = ("Helvetica", 12)
        self.font_label = ("Helvetica", 10, "bold")
        
        # Load all necessary data before setting up UI
        self.load_daily_total()
        self.load_history()
        self.calculate_grand_total() # Calculate the new total

        self.setup_ui()
        self.draw_heatmap() # Draw the visualization on startup

    def setup_ui(self):
        # Container for vertical centering
        container = tk.Frame(self.root, bg=self.bg_color)
        container.pack(expand=True, fill="both", padx=20, pady=10)
        
        # Frame to hold the 2x7 grid of squares
        self.heatmap_frame = tk.Frame(container, bg=self.bg_color)
        self.heatmap_frame.pack(pady=(0, 20), fill="x")

        # --- Grand Total Time Section (New) ---
        self.lbl_grand_total = tk.Label(
            container, 
            text=self.format_grand_total(self.grand_total_seconds), 
            bg=self.bg_color, 
            fg=self.accent_color, 
            font=("Helvetica", 10)
        )
        self.lbl_grand_total.pack(pady=(5, 10))
        
        # --- Divider ---
        tk.Frame(container, height=2, bg="#e0e0e0").pack(fill="x", pady=10)
        
        # --- Total Time Today Section ---
        tk.Label(
            container, 
            text="TOTAL TIME TODAY", 
            bg=self.bg_color, 
            fg="#7f8c8d", 
            font=self.font_label
        ).pack(pady=(20, 5))

        self.lbl_total_time = tk.Label(
            container, 
            text=self.format_time(self.total_accumulated_seconds), 
            bg=self.bg_color, 
            fg=self.text_color, 
            font=("Helvetica", 32, "bold")
        )
        self.lbl_total_time.pack(pady=(0, 10)) # Reduced pady for new reset button placement
        
        # --- Reset Button ---
        self.btn_reset_today = tk.Button(
            container, 
            text="Reset Today's Log", 
            command=self.reset_today,
            bg="#717171",
            fg="white", 
            font=("Helvetica", 8, "bold"), 
            bd=0, 
            padx=10, 
            pady=5,
            activebackground="#717171",
            activeforeground="white",
            cursor="hand2"
        )
        self.btn_reset_today.pack(pady=(0, 20)) # Always pack it
        
        # --- Divider ---
        tk.Frame(container, height=2, bg="#e0e0e0").pack(fill="x", pady=10)

        # --- Current Session Section ---
        tk.Label(
            container, 
            text="CURRENT SESSION", 
            bg=self.bg_color, 
            fg="#7f8c8d", 
            font=self.font_label
        ).pack(pady=(30, 5))

        self.lbl_current_time = tk.Label(
            container, 
            text="00:00:00", 
            bg=self.bg_color, 
            fg=self.accent_color, 
            font=self.font_main
        )
        self.lbl_current_time.pack(pady=(0, 20)) # Adjusted pady to make space for the new button

        # --- Buttons (Start/Stop) ---
        btn_frame = tk.Frame(container, bg=self.bg_color)
        btn_frame.pack(fill="x", pady=(0, 10))

        self.btn_start = tk.Button(
            btn_frame, 
            text="START", 
            command=self.start_timer,
            bg="#2ecc71", 
            fg="white", 
            font=("Helvetica", 14, "bold"), 
            bd=0, 
            padx=20, 
            pady=10,
            activebackground="#27ae60",
            activeforeground="white",
            cursor="hand2"
        )
        self.btn_start.pack(side="left", expand=True, fill="x", padx=(0, 10))

        self.btn_stop = tk.Button(
            btn_frame, 
            text="STOP", 
            command=self.stop_timer,
            bg="#e74c3c", 
            fg="white", 
            font=("Helvetica", 14, "bold"), 
            bd=0, 
            padx=20, 
            pady=10,
            activebackground="#c0392b",
            activeforeground="white",
            state="disabled",
            cursor="arrow"
        )
        self.btn_stop.pack(side="right", expand=True, fill="x", padx=(10, 0))

        # --- Cancel Button (New) ---
        self.btn_cancel = tk.Button(
            container, 
            text="CANCEL SESSION", 
            command=self.cancel_session,
            bg="#f39c12", # Orange color for warning/cancel
            fg="white", 
            font=("Helvetica", 10, "bold"), 
            bd=0, 
            padx=15, 
            pady=8,
            activebackground="#e67e22",
            activeforeground="white",
            state="disabled",
            cursor="arrow"
        )
        self.btn_cancel.pack(fill="x", pady=(10, 20))
        
        # Initialize the state of the reset and cancel buttons
        self._update_reset_button_state()

    def format_time(self, seconds):
        # Convert seconds to a formatted string HH:MM:SS
        return str(timedelta(seconds=int(seconds)))
        
    def format_grand_total(self, total_seconds):
        # Format total time as "Xd Yh Zm (A.B h)"
        days = int(total_seconds // (3600 * 24))
        remaining_seconds = total_seconds % (3600 * 24)
        hours = int(remaining_seconds // 3600)
        minutes = int((remaining_seconds % 3600) // 60)
        
        # Calculate total hours in decimal format (H.M)
        return f"Total Time Logged: {days}d {hours}h {minutes}m ({round(total_seconds / 3600, 2)}h)" # Used full seconds for more accurate decimal hours

    def get_today_str(self):
        return str(date.today())
        
    def get_last_14_days(self):
        # Returns a list of date strings for the last 14 days, including today
        dates = []
        for i in range(14):
            day = date.today() - timedelta(days=13 - i)
            dates.append(str(day))
        return dates

    def load_full_history(self):
        # Load the complete history from the JSON file
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, "r") as f:
                    return json.load(f)
            except (json.JSONDecodeError, ValueError):
                return {}
        return {}

    def calculate_grand_total(self):
        # Sums up all the time entries in the log file
        history = self.load_full_history()
        self.grand_total_seconds = sum(history.values())
        
    def load_history(self):
        # Load history for the heatmap (last 14 days)
        history = self.load_full_history()
        
        # Filter history to only include the last 14 days
        self.daily_history = {
            d: history.get(d, 0.0) 
            for d in self.get_last_14_days()
        }

    def load_daily_total(self):
        # Load only today's total for the main display
        history = self.load_full_history()
        self.total_accumulated_seconds = history.get(self.get_today_str(), 0.0)

    def save_daily_total(self):
        # Read existing file first to preserve history of other days
        history = self.load_full_history()

        # Update today's entry
        history[self.get_today_str()] = self.total_accumulated_seconds

        # Write back to file
        with open(self.data_file, "w") as f:
            json.dump(history, f, indent=4)
            
    def calculate_color(self, seconds):
        # Cap max time, convert from hours to seconds
        MAX_SECONDS = 6.5 * 3600
        
        # Interpolation factor (0.0 to 1.0)
        intensity = min(seconds / MAX_SECONDS, 1.0)
        
        # White color components (R, G, B)
        R0, G0, B0 = 255, 255, 255
        # Deep Blue color components (e.g., #1d4ed8 / indigo-700)
        Rf, Gf, Bf = 29, 78, 216
        
        # Interpolate each component
        R = int(R0 - intensity * (R0 - Rf))
        G = int(G0 - intensity * (G0 - Gf))
        B = int(B0 - intensity * (B0 - Bf))
        
        # Convert to hexadecimal color string
        return f'#{R:02x}{G:02x}{B:02x}'

    def draw_heatmap(self):
        # Clear existing widgets
        for widget in self.heatmap_frame.winfo_children():
            widget.destroy()

        # Get the list of dates for the last 14 days
        dates = self.get_last_14_days()
        
        # Day names for display
        day_names = ["Mo", "Tu", "We", "Th", "Fr", "Sa", "Su"]
        
        # Add day name labels
        for i, name in enumerate(day_names):
            tk.Label(self.heatmap_frame, text=name, bg=self.bg_color, fg="#7f8c8d", font=("Helvetica", 8)).grid(row=0, column=i+1, padx=2)

        # Draw the 14 squares
        for i, date_str in enumerate(dates):
            seconds = self.daily_history.get(date_str, 0.0)
            color = self.calculate_color(seconds)
            
            # Day of the week (Monday=0, Sunday=6)
            date_obj = date.fromisoformat(date_str)
            
            # Calculate grid position:
            col = (i % 7) + 1 # 1 to 7
            row = (i // 7) + 1 # 1 or 2 (start after day name labels)
            
            # Create a small square label
            square = tk.Label(
                self.heatmap_frame, 
                width=2, 
                height=1, 
                bg=color, 
                relief="raised",
                bd=1
            )
            square.grid(row=row, column=col, padx=2, pady=2, sticky="nsew")
            
            # Optional: Add small day number inside the square
            day_num = date_obj.day
            square.config(text=str(day_num), font=("Helvetica", 6), fg="#ffffff" if seconds > 3600 else "#333333")
            
            # Bind hover events to show tooltip
            hours_mins_secs = self.format_time(seconds)
            square.bind("<Enter>", lambda e, h=hours_mins_secs, d=date_obj: self.tooltip_text.set(f"{d.strftime('%b %d')}: {h}"))
            square.bind("<Leave>", lambda e: self.tooltip_text.set("Hover over a square to see time."))
            
        # Add a placeholder label for tooltips below the heatmap
        self.tooltip_text = tk.StringVar(value="Hover over a square to see time.")
        tk.Label(
            self.heatmap_frame, 
            textvariable=self.tooltip_text, 
            bg=self.bg_color, 
            fg="#7f8c8d", 
            font=("Helvetica", 8)
        ).grid(row=3, column=1, columnspan=7, pady=(5, 0))

    def _update_reset_button_state(self):
        """Enable/disable the reset button based on today's accumulated time."""
        if self.total_accumulated_seconds > 0:
            self.btn_reset_today.config(state="normal", bg="#f39c12", cursor="hand2")
        else:
            self.btn_reset_today.config(state="disabled", bg="#cccccc", cursor="arrow")
            
    def _update_session_buttons_state(self):
        """Enable/disable start, stop, and cancel buttons based on session state."""
        if self.running:
            # Running state
            self.btn_start.config(state="disabled", bg="#95a5a6", cursor="arrow")
            self.btn_stop.config(state="normal", bg="#e74c3c", cursor="hand2")
            self.btn_cancel.config(state="normal", bg="#f39c12", cursor="hand2")
        else:
            # Stopped state
            self.btn_start.config(state="normal", bg="#2ecc71", cursor="hand2")
            self.btn_stop.config(state="disabled", bg="#95a5a6", cursor="arrow")
            self.btn_cancel.config(state="disabled", bg="#cccccc", cursor="arrow")

    def reset_today(self):
        """Resets today's accumulated time after a confirmation."""
        # Check if there is anything to reset
        if self.total_accumulated_seconds <= 0:
            return

        # Use Tkinter messagebox for confirmation
        confirm = tkinter.messagebox.askyesno(
            "Confirm Reset",
            f"Are you sure you want to permanently reset the total time logged for TODAY ({self.format_time(self.total_accumulated_seconds)})? This action cannot be undone."
        )

        if confirm:
            # 1. Reset the internal state for today
            self.total_accumulated_seconds = 0.0
            
            # 2. Update the log file (self.save_daily_total handles overwriting today's entry)
            self.save_daily_total()
            
            # 3. Recalculate and update all displays
            self.load_history() # Reload history for heatmap
            self.calculate_grand_total() # Recalculate grand total
            self.draw_heatmap()
            
            # Update Total Displays
            self.lbl_total_time.config(text=self.format_time(self.total_accumulated_seconds))
            self.lbl_grand_total.config(text=self.format_grand_total(self.grand_total_seconds))
            
            # 4. Update button states
            self._update_reset_button_state()
            
    def cancel_session(self):
        """Cancels the current running session, discarding the elapsed time."""
        if not self.running:
            return

        # Use Tkinter messagebox for confirmation
        elapsed_time = time.time() - self.start_timestamp
        confirm = tkinter.messagebox.askyesno(
            "Confirm Cancel Session",
            f"Are you sure you want to cancel the current session of {self.format_time(elapsed_time)}?\n\nThis time will be completely discarded and WILL NOT be added to today's total."
        )

        if confirm:
            # 1. Stop the running state without logging the time
            self.running = False
            self.start_timestamp = None
            
            # 2. Reset Current Display
            self.lbl_current_time.config(text="00:00:00")
            
            # 3. Update button states
            self._update_session_buttons_state() # Will re-enable START and disable STOP/CANCEL

    def start_timer(self):
        if not self.running:
            self.running = True
            self.start_timestamp = time.time()
            self.today_date_str = self.get_today_str() # Ensure we start with today's date
            
            # Update button states
            self._update_session_buttons_state()
            
            self.update_clock()

    def stop_timer(self):
        if self.running:
            self.running = False
            
            # Calculate final session duration
            session_duration = time.time() - self.start_timestamp
            
            # Check if the day rolled over during the session
            current_day_str = self.get_today_str()
            if self.today_date_str != current_day_str:
                # If the timer started yesterday and stopped today, the time
                # must be split between the two days.
                
                # Time until midnight (end of the start day)
                midnight_today = datetime.strptime(current_day_str, '%Y-%m-%d')
                time_until_midnight = midnight_today.timestamp() - self.start_timestamp
                
                # The rest of the time belongs to the new day
                time_after_midnight = session_duration - time_until_midnight
                
                # Add time_until_midnight to the *old* date's total
                self._update_daily_total(self.today_date_str, time_until_midnight)
                
                # Set today's accumulated total to the time since midnight
                self.total_accumulated_seconds = time_after_midnight
                
                # Update the date variable
                self.today_date_str = current_day_str
            else:
                # Normal stop: Add session duration to today's total
                self.total_accumulated_seconds += session_duration
            
            # Save the final daily total (for today)
            self.save_daily_total()
            
            # Recalculate and update all displays
            self.load_history() # Reload history for heatmap
            self.calculate_grand_total() # Recalculate grand total
            self.draw_heatmap()
            
            # Update Total Displays
            self.lbl_total_time.config(text=self.format_time(self.total_accumulated_seconds))
            self.lbl_grand_total.config(text=self.format_grand_total(self.grand_total_seconds))
            
            # Reset Current Display
            self.lbl_current_time.config(text="00:00:00")
            
            # Update button states
            self._update_session_buttons_state()
            self._update_reset_button_state()
            
    def _update_daily_total(self, day_str, seconds_to_add):
        """Helper to safely add time to a specific day in the log."""
        history = self.load_full_history()
        current_total = history.get(day_str, 0.0)
        history[day_str] = current_total + seconds_to_add
        with open(self.data_file, "w") as f:
            json.dump(history, f, indent=4)
            
    def update_clock(self):
        if self.running:
            current_time = time.time()
            elapsed = current_time - self.start_timestamp
            self.lbl_current_time.config(text=self.format_time(elapsed))
            
            # --- NEW DAY ROLLOVER CHECK ---
            current_day_str = self.get_today_str()
            
            if current_day_str != self.today_date_str:
                print(f"Day Rollover detected: {self.today_date_str} -> {current_day_str}")
                
                # 1. Calculate the time accumulated for the OLD day (time until midnight)
                midnight_old_day = datetime.strptime(current_day_str, '%Y-%m-%d').timestamp()
                time_in_old_day = midnight_old_day - self.start_timestamp
                
                # 2. Add the time_in_old_day to the old date's total and save
                # We need to load the *old* daily total first to add to it.
                # Note: The original code's logic here was adding the session time *plus* the old daily total, 
                # which would double-count. It is corrected in stop_timer, but since the timer is running here,
                # we just need to log the time until midnight and reset the counter for the new day.
                self._update_daily_total(self.today_date_str, time_in_old_day)
                
                # 3. Reset state for the NEW day
                self.today_date_str = current_day_str
                self.total_accumulated_seconds = 0.0 # Start fresh total for the new day
                self.start_timestamp = midnight_old_day # Reset session start to midnight
                
                # 4. Update the UI displays immediately
                self.load_history() # Reload history to update heatmap data
                self.calculate_grand_total()
                self.draw_heatmap()
                self.lbl_total_time.config(text=self.format_time(self.total_accumulated_seconds))
                self.lbl_grand_total.config(text=self.format_grand_total(self.grand_total_seconds))
                self._update_reset_button_state() # Update reset button state
            
            # Schedule next update in 100ms (0.1s)
            self.root.after(100, self.update_clock)

if __name__ == "__main__":
    root = tk.Tk()
    app = TimeTrackerApp(root)
    root.mainloop()
