import tkinter as tk
from tkinter import ttk, messagebox


class TestApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Тест по программированию")
        self.geometry("600x300")

        self.current_question = 0
        self.correct_answers_count = 0  # Добавлено для подсчета правильных ответов
        self.user_answers = []  # Список для хранения ответов пользователя

        # Метки вверху и внизу
        self.top_label = ttk.Label(self, text="Тема теста: Строки в python")
        self.top_label.pack(pady=10)

        self.bottom_label = ttk.Label(self, text="Шовдра 23-ВТ-1")
        self.bottom_label.pack(side="bottom", pady=10)

        self.questions = self.load_questions("questions.txt")
        self.answers = self.load_answers("answers.txt")

        self.create_main_menu()

    def load_questions(self, filename):
        questions = []
        with open(filename, "r", encoding="utf-8") as file:
            for line in file:
                data = line.strip().split("|")
                question_type = data[0]
                question_text = data[1]
                options = data[2].split(",") if data[2] else []
                questions.append({"type": question_type, "question": question_text, "options": options})
        return questions

    def load_answers(self, filename):
        answers = []
        with open(filename, "r", encoding="utf-8") as file:
            for line in file:
                data = line.strip().split("|")
                question_type = data[0]
                if question_type == "single":
                    answer = int(data[1])
                elif question_type == "multiple":
                    answer = list(map(int, data[1].split(",")))
                elif question_type == "text":
                    answer = data[1]
                answers.append(answer)
        return answers

    def create_main_menu(self):
        self.clear_frame()

        btn_start = ttk.Button(self, text="Начать тест", command=self.start_test)
        btn_start.pack(pady=10)

        btn_exit = ttk.Button(self, text="Выйти", command=self.quit)
        btn_exit.pack(pady=10)

    def start_test(self):
        self.top_label.config(text="Прохождение теста")
        self.bottom_label.config(text="Удачи!")
        self.current_question = 0
        self.correct_answers_count = 0  # Сброс счетчика при начале нового теста
        self.user_answers = []  # Сброс списка ответов пользователя
        self.create_widgets()

    def create_widgets(self):
        self.clear_frame()

        if self.current_question < len(self.questions):
            question = self.questions[self.current_question]
            lbl = ttk.Label(self, text=question["question"])
            lbl.pack(pady=10)

            if question["type"] == "single":
                self.var_single = tk.IntVar()
                for idx, option in enumerate(question["options"]):
                    rb = ttk.Radiobutton(self, text=option, variable=self.var_single, value=idx)
                    rb.pack(anchor='w')

            elif question["type"] == "multiple":
                self.vars_multiple = []
                for idx, option in enumerate(question["options"]):
                    var = tk.IntVar()
                    cb = ttk.Checkbutton(self, text=option, variable=var)
                    cb.pack(anchor='w')
                    self.vars_multiple.append(var)

            elif question["type"] == "text":
                self.entry_text = ttk.Entry(self)
                self.entry_text.pack(pady=10)

            btn_next = ttk.Button(self, text="Далее", command=self.next_question)
            btn_next.pack(pady=10)
        else:
            self.show_results()

    def clear_frame(self):
        for widget in self.winfo_children():
            if widget not in [self.top_label, self.bottom_label]:
                widget.destroy()

    def next_question(self):
        question = self.questions[self.current_question]
        answer = self.answers[self.current_question]

        user_answer = None

        if question["type"] == "single":
            user_answer = self.var_single.get()
            if user_answer == answer:
                self.correct_answers_count += 1

        elif question["type"] == "multiple":
            user_answer = [var.get() for var in self.vars_multiple]
            if user_answer == [1 if i in answer else 0 for i in range(len(user_answer))]:
                self.correct_answers_count += 1

        elif question["type"] == "text":
            user_answer = self.entry_text.get().strip().lower()
            if user_answer == answer.strip().lower():
                self.correct_answers_count += 1

        self.user_answers.append(user_answer)
        self.current_question += 1
        self.create_widgets()

    def show_results(self):
        self.clear_frame()

        lbl = ttk.Label(self, text="Тест завершен! Спасибо за участие.")
        lbl.pack(pady=10)

        result_msg = f"Вы ответили правильно на {self.correct_answers_count} из {len(self.questions)} вопросов."
        result_label = ttk.Label(self, text=result_msg)
        result_label.pack(pady=10)

        btn_show_answers = ttk.Button(self, text="Показать ответы", command=self.show_answers)
        btn_show_answers.pack(pady=10)

        btn_exit = ttk.Button(self, text="Выход", command=self.quit)
        btn_exit.pack(pady=10)

    def show_answers(self):
        answers_window = tk.Toplevel(self)
        answers_window.title("Ответы")

        for idx, question in enumerate(self.questions):
            user_answer = self.user_answers[idx]
            correct_answer = self.answers[idx]

            question_text = question["question"]
            answer_text = ""

            if question["type"] == "single":
                answer_text = f"Ваш ответ: {question['options'][user_answer] if user_answer is not None else 'Не выбран'}, Правильный ответ: {question['options'][correct_answer]}"
            elif question["type"] == "multiple":
                user_answer_text = ", ".join(
                    [question['options'][i] for i in range(len(user_answer)) if user_answer[i] == 1])
                correct_answer_text = ", ".join([question['options'][i] for i in correct_answer])
                answer_text = f"Ваш ответ: {user_answer_text}, Правильный ответ: {correct_answer_text}"
            elif question["type"] == "text":
                answer_text = f"Ваш ответ: {user_answer}, Правильный ответ: {correct_answer}"

            ttk.Label(answers_window, text=f"Вопрос {idx + 1}: {question_text}").pack(anchor='w')
            ttk.Label(answers_window, text=answer_text).pack(anchor='w', padx=20, pady=5)


if __name__ == "__main__":
    app = TestApp()
    app.mainloop()
