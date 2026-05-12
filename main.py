import customtkinter as ctk
import json
import os

TASKS_FILE = "tasks.json"

class TodoApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # App configuration
        self.title("To-Do List")
        self.geometry("600x500")
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        self.tasks = []
        self.load_tasks()

        # --- Top Frame (Input) ---
        self.top_frame = ctk.CTkFrame(self)
        self.top_frame.grid(row=0, column=0, padx=10, pady=(10, 5), sticky="ew")
        self.top_frame.grid_columnconfigure(0, weight=1)

        self.task_entry = ctk.CTkEntry(self.top_frame, placeholder_text="Enter a new task...")
        self.task_entry.grid(row=0, column=0, padx=(10, 5), pady=10, sticky="ew")
        self.task_entry.bind("<Return>", lambda event: self.add_task())

        self.category_var = ctk.StringVar(value="Personal")
        self.category_menu = ctk.CTkOptionMenu(
            self.top_frame, 
            values=["Personal", "Work", "Urgent", "Other"],
            variable=self.category_var
        )
        self.category_menu.grid(row=0, column=1, padx=5, pady=10)

        self.add_btn = ctk.CTkButton(self.top_frame, text="Add Task", width=100, command=self.add_task)
        self.add_btn.grid(row=0, column=2, padx=(5, 10), pady=10)

        # --- Settings Frame (Theme) ---
        self.settings_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.settings_frame.grid(row=1, column=0, padx=10, pady=5, sticky="ew")
        
        self.theme_switch_var = ctk.StringVar(value="Dark")
        self.theme_switch = ctk.CTkSwitch(
            self.settings_frame, text="Dark Mode", 
            command=self.toggle_theme,
            variable=self.theme_switch_var, 
            onvalue="Dark", offvalue="Light"
        )
        self.theme_switch.pack(side="right")
        
        # --- List Frame (Tasks) ---
        self.scrollable_frame = ctk.CTkScrollableFrame(self, label_text="Your Tasks")
        self.scrollable_frame.grid(row=2, column=0, padx=10, pady=(5, 10), sticky="nsew")
        self.scrollable_frame.grid_columnconfigure(0, weight=1)
        
        self.task_widgets = []
        
        # Initial render
        ctk.set_appearance_mode("dark")
        self.render_tasks()

    def load_tasks(self):
        if os.path.exists(TASKS_FILE):
            try:
                with open(TASKS_FILE, "r") as f:
                    self.tasks = json.load(f)
            except Exception:
                self.tasks = []

    def save_tasks(self):
        with open(TASKS_FILE, "w") as f:
            json.dump(self.tasks, f, indent=4)

    def add_task(self):
        task_text = self.task_entry.get().strip()
        if task_text:
            category = self.category_var.get()
            self.tasks.append({
                "text": task_text,
                "category": category,
                "completed": False
            })
            self.task_entry.delete(0, 'end')
            self.save_tasks()
            self.render_tasks()

    def toggle_task(self, index):
        self.tasks[index]["completed"] = not self.tasks[index]["completed"]
        self.save_tasks()
        self.render_tasks()

    def delete_task(self, index):
        del self.tasks[index]
        self.save_tasks()
        self.render_tasks()

    def render_tasks(self):
        # Clear existing widgets
        for widget_dict in self.task_widgets:
            widget_dict['frame'].destroy()
        self.task_widgets.clear()

        # Render tasks
        for i, task in enumerate(self.tasks):
            task_frame = ctk.CTkFrame(self.scrollable_frame)
            task_frame.grid(row=i, column=0, padx=5, pady=5, sticky="ew")
            task_frame.grid_columnconfigure(1, weight=1)

            checkbox_var = ctk.BooleanVar(value=task["completed"])
            checkbox = ctk.CTkCheckBox(
                task_frame, 
                text="", 
                variable=checkbox_var,
                width=24,
                command=lambda idx=i: self.toggle_task(idx)
            )
            checkbox.grid(row=0, column=0, padx=(10, 5), pady=10)

            # Style text based on completion
            text_color = "gray" if task["completed"] else ("white" if ctk.get_appearance_mode() == "Dark" else "black")
            font = ctk.CTkFont(overstrike=task["completed"])
            
            task_label = ctk.CTkLabel(
                task_frame, 
                text=task["text"], 
                font=font,
                text_color=text_color,
                anchor="w"
            )
            task_label.grid(row=0, column=1, padx=5, pady=10, sticky="ew")

            category_badge = ctk.CTkLabel(
                task_frame, 
                text=f" {task['category']} ",
                fg_color=("gray70", "gray30"),
                corner_radius=5
            )
            category_badge.grid(row=0, column=2, padx=5, pady=10)

            delete_btn = ctk.CTkButton(
                task_frame, 
                text="X", 
                width=30, 
                fg_color="#ff4c4c", 
                hover_color="#cc0000",
                command=lambda idx=i: self.delete_task(idx)
            )
            delete_btn.grid(row=0, column=3, padx=(5, 10), pady=10)

            self.task_widgets.append({'frame': task_frame})

    def toggle_theme(self):
        current_mode = self.theme_switch_var.get()
        if current_mode == "Dark":
            ctk.set_appearance_mode("dark")
        else:
            ctk.set_appearance_mode("light")
        self.render_tasks()

if __name__ == "__main__":
    app = TodoApp()
    app.mainloop()
