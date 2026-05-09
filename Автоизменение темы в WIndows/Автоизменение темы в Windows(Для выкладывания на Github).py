import winreg
import ctypes
import json
import os
from datetime import datetime
from tkinter import *
#Настройки окна
wnd = Tk()
wnd.title("Автоизменение темы в Windows")
wnd.geometry("320x400")
wnd.resizable(False,False)
#Глобальные переменные
DEFAULT_DAY = "8:00"
DEFAULT_NIGHT = "20:00"
REG_PATH = r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize"
SETTINGS_FILE = "settings.json"
#Загрузка настроек из файла
def load_settings():
    if os.path.exists(SETTINGS_FILE):
        try:
            with open(SETTINGS_FILE, "r") as f:
                data = json.load(f)
                return data.get("day", DEFAULT_DAY), data.get("night", DEFAULT_NIGHT)
        except:
            pass
    return Day_Time_Start,Night_Time_Start
#Сохранение функции сохранения файла в переменную
Day_Time_Start, Night_Time_Start = load_settings()
#Функции
def set_theme(dark_mode=True):
    value = 0 if dark_mode else 1
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, REG_PATH) as key:
            current_val, _ = winreg.QueryValueEx(key, "AppsUseLightTheme")
        if current_val != value:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, REG_PATH, 0, winreg.KEY_SET_VALUE) as key:
                winreg.SetValueEx(key, "AppsUseLightTheme", 0, winreg.REG_DWORD, value)
                winreg.SetValueEx(key, "SystemUsesLightTheme", 0, winreg.REG_DWORD, value)
            ctypes.windll.user32.PostMessageW(0xFFFF, 0x001A, 0, 0)
            print(f"Тема изменена на {'Темную' if dark_mode else 'Светлую'}")
    except Exception as e:
        print(f"Ошибка реестра: {e}")
        
def check_time():
    global Day_Time_Start,Night_Time_Start
    now = datetime.now().strftime("%H:%M")
    if now == Night_Time_Start:
        set_theme(dark_mode=True)
        status_label1.config(text="Режим: Вечерний (Темная тема)")
    elif now == Day_Time_Start:
        set_theme(dark_mode=False)
        status_label1.config(text="Режим: Дневной (Светлая тема)")
    time_label.config(text=f"Текущее время: {datetime.now().strftime('%H:%M:%S')}")
    wnd.after(1000, check_time)
    
def initial_check():
    try:
        hour = datetime.now().hour
        t_day = datetime.strptime(Day_Time_Start, "%H:%M").time()
        t_night = datetime.strptime(Night_Time_Start, "%H:%M").time()
        if hour >= t_night or hour < t_start:
            set_theme(True)
            status_label1.config(text="Режим: Вечерний (Темная)")
        else:
            set_theme(False)
            status_label1.config(text="Режим: Дневной (Светлая)")
    except:
        set_theme(False)

def add_Start_Time():
    global Day_Time_Start, Night_Time_Start
    raw_day = entry1.get().strip()
    raw_night = entry2.get().strip()
    try:
        Day_Time_Start = datetime.strptime(raw_day, "%H:%M").strftime("%H:%M")
        Night_Time_Start = datetime.strptime(raw_night, "%H:%M").strftime("%H:%M")
        entry1.delete(0, END)
        entry1.insert(0, Day_Time_Start)
        entry2.delete(0, END)
        entry2.insert(0, Night_Time_Start)
        with open(SETTINGS_FILE, "w") as f:
            json.dump({"day": Day_Time_Start, "night": Night_Time_Start}, f)
        status_label2.config(text=f"Сохранено: {Day_Time_Start} и {Night_Time_Start}", fg="blue")
        initial_check()
    except ValueError:
        status_label2.config(text="Ошибка! Формат должен быть ЧЧ:ММ", fg="red")
#Размещение виджетов(Текста)
time_label = Label(wnd, text="", font=("Arial", 12))
time_label.grid(column=0,row=0,padx=10,pady=10)
status_label1 = Label(wnd, text="Мониторинг запущен", fg="green")
status_label1.grid(column=0,row=1,padx=10,pady=10)
status_label2 = Label(wnd, text="Тема будет сменена в 8:00 и в 20:00", fg="blue")
status_label2.grid(column=0,row=2,padx=10,pady=10)
#Размещение виджетов(Кнопки для ручной проверки)
btn_frame = LabelFrame(wnd)
btn_frame.grid(column=0,row=3,padx=10,pady=10)
btn_label = Label(btn_frame,text="Смена темы")
btn_label.grid(column=0,row=0,columnspan=2,padx=10,pady=10)
button1 = Button(btn_frame, text="Темная", command=lambda: set_theme(True),width=15)
button1.grid(column=0,row=1,padx=10,pady=10)
button2 = Button(btn_frame, text="Светлая", command=lambda: set_theme(False),width=15)
button2.grid(column=1,row=1,padx=10,pady=10)
#Размещение виджетов(Поля ввода для настройки времени)
entr_frame = LabelFrame(wnd)
entr_frame.grid(column=0,row=4,padx=10,pady=10)
entr_label1 = Label(entr_frame,text="Время переключения\nна светлую тему")
entr_label1.grid(column=0,row=0,padx=10,pady=10)
entr_label2 = Label(entr_frame,text="Время переключения\nна темную тему")
entr_label2.grid(column=1,row=0,padx=10,pady=10)
entry1 = Entry(entr_frame,width=14)
entry1.grid(column=0,row=1,padx=10,pady=10)
entry2 = Entry(entr_frame,width=14)
entry2.grid(column=1,row=1,padx=10,pady=10)
button3 = Button(entr_frame,text="Добавить время", command=add_Start_Time)
button3.grid(column=0,row=2,columnspan=2,padx=10,pady=10)
#Вставка времени в строки ввода
entry1.insert(0,Day_Time_Start)
entry2.insert(0,Night_Time_Start)
#Запускаем циклы проверки времени
initial_check()
check_time()
#Конец программы
wnd.mainloop()

