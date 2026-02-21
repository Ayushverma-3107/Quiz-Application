import tkinter as tk
from tkinter import messagebox, ttk
import json
import random
import winsound

# ---------------- QUESTIONS WITH CATEGORY ----------------
all_questions = {
    "Python": [
        {
            "question": "Correct extension for Python file?",
            "options": [".pt", ".py", ".pyt", ".python"],
            "answer": ".py"
        },
        {
            "question": "Keyword to define function?",
            "options": ["func", "define", "def", "function"],
            "answer": "def"
        }
    ],
    "Basics": [
        {
            "question": "Text data type?",
            "options": ["int", "float", "str", "bool"],
            "answer": "str"
        },
        {
            "question": "Comment symbol?",
            "options": ["//", "/* */", "#", "<!-- -->"],
            "answer": "#"
        }
    ]
}

TIME_PER_QUESTION = 10


class QuizApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Advanced Quiz")
        self.root.geometry("520x450")

        self.dark = True
        self.category = None
        self.timer = TIME_PER_QUESTION
        self.timer_id = None

        self.start_screen()

    # ---------------- START SCREEN ----------------
    def start_screen(self):
        self.clear()

        tk.Label(self.root, text="Select Category",
                 font=("Arial", 18, "bold")).pack(pady=20)

        for cat in all_questions.keys():
            tk.Button(self.root, text=cat, width=20,
                      command=lambda c=cat: self.start_quiz(c)).pack(pady=5)

    # ---------------- START QUIZ ----------------
    def start_quiz(self, category):
        self.category = category
        self.questions = all_questions[category].copy()

        random.shuffle(self.questions)

        self.q_no = 0
        self.score = 0
        self.answers = {}
        self.selected = tk.StringVar()

        self.build_ui()
        self.load_question()
        self.start_timer()

    # ---------------- UI ----------------
    def build_ui(self):
        self.clear()

        self.theme_btn = tk.Button(self.root, text="Toggle Theme",
                                   command=self.toggle_theme)
        self.theme_btn.pack()

        self.progress = ttk.Progressbar(self.root, length=400)
        self.progress.pack(pady=10)

        self.timer_label = tk.Label(self.root, text="")
        self.timer_label.pack()

        self.question_label = tk.Label(self.root, wraplength=450,
                                       font=("Arial", 14))
        self.question_label.pack(pady=10)

        self.radio_buttons = []
        for i in range(4):
            rb = tk.Radiobutton(self.root, variable=self.selected, value="")
            rb.pack(anchor="w", padx=40)
            self.radio_buttons.append(rb)

        nav = tk.Frame(self.root)
        nav.pack(pady=10)

        tk.Button(nav, text="Previous", command=self.prev_q).grid(row=0, column=0, padx=5)
        tk.Button(nav, text="Next", command=self.next_q).grid(row=0, column=1, padx=5)
        tk.Button(nav, text="Restart", command=self.restart).grid(row=0, column=2, padx=5)

    # ---------------- LOAD QUESTION ----------------
    def load_question(self):
        q = self.questions[self.q_no]

        self.selected.set(self.answers.get(self.q_no))

        self.question_label.config(text=f"Q{self.q_no+1}. {q['question']}")

        for i, opt in enumerate(q["options"]):
            self.radio_buttons[i].config(text=opt, value=opt)

        self.progress["value"] = (self.q_no / len(self.questions)) * 100

    # ---------------- TIMER ----------------
    def start_timer(self):
        self.timer = TIME_PER_QUESTION
        self.update_timer()

    def update_timer(self):
        self.timer_label.config(text=f"Time: {self.timer}")

        if self.timer <= 0:
            self.next_q()
            return

        self.timer -= 1
        self.timer_id = self.root.after(1000, self.update_timer)

    # ---------------- NAV ----------------
    def save_answer(self):
        self.answers[self.q_no] = self.selected.get()

    def next_q(self):
        winsound.Beep(800, 120)
        self.save_answer()

        if self.q_no < len(self.questions)-1:
            self.q_no += 1
            self.load_question()
            self.reset_timer()
        else:
            self.finish()

    def prev_q(self):
        self.save_answer()
        if self.q_no > 0:
            self.q_no -= 1
            self.load_question()
            self.reset_timer()

    # ---------------- FINISH ----------------
    def finish(self):
        self.calculate_score()

        percent = (self.score/len(self.questions))*100

        self.save_result(percent)

        messagebox.showinfo("Result",
                            f"Score: {self.score}/{len(self.questions)}\n"
                            f"Percentage: {percent:.2f}%")

        self.start_screen()

    def calculate_score(self):
        self.score = 0
        for i, ans in self.answers.items():
            if ans == self.questions[i]["answer"]:
                self.score += 1

    # ---------------- SAVE RESULT ----------------
    def save_result(self, percent):
        data = {
            "category": self.category,
            "score": self.score,
            "percentage": percent
        }

        with open("result.json", "w") as f:
            json.dump(data, f, indent=4)

    # ---------------- UTIL ----------------
    def restart(self):
        self.start_quiz(self.category)

    def reset_timer(self):
        if self.timer_id:
            self.root.after_cancel(self.timer_id)
        self.start_timer()

    def toggle_theme(self):
        self.dark = not self.dark
        bg = "#1e1e2f" if self.dark else "white"
        fg = "white" if self.dark else "black"

        self.root.config(bg=bg)
        for w in self.root.winfo_children():
            try:
                w.config(bg=bg, fg=fg)
            except:
                pass

    def clear(self):
        for w in self.root.winfo_children():
            w.destroy()


# ---------------- RUN ----------------
root = tk.Tk()
QuizApp(root)
root.mainloop()