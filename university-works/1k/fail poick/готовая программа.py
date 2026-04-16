import tkinter
from tkinter import *
con = []
tur = []
cost = []
m = []
class NewWindow(Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Программа расчета")
        self.geometry("600x550")
        self.config(bg="grey")
        self.metka = Label(self, text="Шовдра 23-ВТ-1-1", bg="#808080", fg="#ff0000")
        self.metka.place(x=1, y=1)
        self.close_button1 = Button(self, text="Закрыть", command=self.close, fg='red', bg='#363636')
        self.close_button1.place(x=1, y=25)
        self.file_lab = Label(self, text='Имя файла',bg='#363636', fg='white')
        self.file_lab.place(x=200,y=1)
        self.file_entry = Entry(self, bg="white", fg="black")
        self.file_entry.place(x=170,y=20)
        self.op = Button(self, text="Открыть файл", fg='green', bg='#363636', command=self.openf)
        self.op.place(x=200,y=40)
        self.clabel = Label(self, text='Укажите продолжительность тура, которую вы хотите', bg='#363636', fg='white')
        self.clabel.place(x=85, y=65)
        self.centry = Entry(self, bg="white", fg="black")
        self.centry.place(x=170, y=90)
        self.rach = Button(self, text='Выполнить расчет', bg='#363636', fg='white', command=self.rand)
        self.rach.place(x=180, y=110)
        self.result = Label(self, text='количество маршрутов:', bg='white', fg='Purple')
        self.result.place(x=175, y=140)
        self.rez = Text(self, bg='#363636', fg='white')
        self.rez.place(x=1, y=160)
    def openf(self):
        filename = self.file_entry.get()
        global con
        global tur
        global m
        global cost
        try:
            self.file = open(filename, 'r')
            for i in self.file.readlines():
                con.append(i.split(' ')[0])
                tur.append(int(i.split(' ')[1]))
                cost.append(int(i.split(' ')[2]))
                i = i.strip()
                m.append(i.split(' ')[3])
        except FileNotFoundError:
            self.file_entry.delete(0, tkinter.END)
            self.file_entry.insert(0, 'Файл не найден')
    def rand(self):
       self.rez.delete('1.0', tkinter.END)
       try:
           c = int(self.centry.get())
       except ValueError:
           self.centry.delete(0, tkinter.END)
           self.rez.insert(tkinter.END, 'Введите пожалуйста число ')
       if len(m) == 0:
           self.rez.insert(tkinter.END, 'проверьте ввели вы файл и открыли ли вы его')
       else:
           xed = 0
           count = 0
           for j in tur:
               if j <= c:
                   self.rez.insert(0.0, f'{con[count], cost[count], m[count]}\n')
                   xed = xed + 1
               count = count + 1
           if xed == 0:
               self.rez.insert(0.0, 'Таких стран не найдено')
               self.result.config(text="Количество маршрутов: " + str(xed), bg='black', fg='red')
           else:
               self.result.config(text= "Количество маршрутов: " + str(xed), bg='navy', fg='lime')
    def close(self):
        try:
           self.file.close()
           self.quit()
        except AttributeError:
            self.quit()
        else:
            self.file.close()
            self.quit()
class MainApplication(Tk):
    def __init__(self):
        super().__init__()
        self.title("Меню")
        self.geometry("250x200")
        self.metka = Label(self, text="Шовдра 23-ВТ-1-1", bg="#808080", fg="#ff0000")
        self.metka.place(x=1, y=1)

        # Создаем кнопку "Начать"
        start_button = Button(self, text="Начать", command=self.open_new_window, fg='blue')
        start_button.place(x=50,y=50)
        close_button = Button(self, text="Закрыть", command=self.quit, fg='red')
        close_button.place(x=120,y=50)

    def open_new_window(self):
        new_window = NewWindow(self)


if __name__ == "__main__":
    app = MainApplication()
    app.mainloop()
##print(con)
##print(tur)
##print(cost)
##print(m)

