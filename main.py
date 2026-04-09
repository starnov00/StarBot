try:
    import speech_recognition as sr
    SPEECH_AVAILABLE = True
except ImportError:
    SPEECH_AVAILABLE = False
    
import pyttsx3
import datetime
import webbrowser
import os
import json
import subprocess
import psutil

class SmartVoiceAssistant:
    def __init__(self, name="Звезда"):
        self.name = name
        self.notes_file = "notes.json"
        self.notes = self.load_notes()
        
        print(f"SPEECH_AVAILABLE: {SPEECH_AVAILABLE}")
        self.speech_mode = SPEECH_AVAILABLE
        
        if self.speech_mode:
            self.setup_speech()
        
        self.setup_tts()
        self.setup_commands()
    
    def setup_speech(self):
        try:
            self.recognizer = sr.Recognizer()
            self.recognizer.energy_threshold = 300
            self.recognizer.pause_threshold = 0.8
            
            self.microphone = sr.Microphone()
            
            with self.microphone as source:
                print("Калибровка микрофона...")
                self.recognizer.adjust_for_ambient_noise(source, duration=1)
                print("Готов к работе!")
                
        except Exception as e:
            self.speech_mode = False
            print(f"Ошибка микрофона: {e}")
    
    def setup_tts(self):
        self.tts_engine = pyttsx3.init()
        voices = self.tts_engine.getProperty('voices')
        for voice in voices:
            if 'russian' in voice.name.lower():
                self.tts_engine.setProperty('voice', voice.id)
                break
        self.tts_engine.setProperty('rate', 160)
    
    def setup_commands(self):
        self.programs = {
            'блокнот': 'notepad',
            'калькулятор': 'calc',
            'paint': 'mspaint',
            'chrome': 'chrome',
            'firefox': 'firefox',
            'discord': 'discord',
            'steam': 'steam',
            'word': 'winword',
            'excel': 'excel'
        }
        
        self.websites = {
            'youtube': 'https://youtube.com',
            'ютуб': 'https://youtube.com',
            'google': 'https://google.com',
            'гугл': 'https://google.com',
            'github': 'https://github.com',
            'вконтакте': 'https://vk.com',
            'vk': 'https://vk.com',
            'яндекс': 'https://yandex.ru'
        }
    
    def load_notes(self):
        try:
            with open(self.notes_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            return []
    
    def save_notes(self):
        with open(self.notes_file, 'w', encoding='utf-8') as f:
            json.dump(self.notes, f, ensure_ascii=False, indent=2)
    
    def speak(self, text):
        print(f"{self.name}: {text}")
        try:
            self.tts_engine.say(text)
            self.tts_engine.runAndWait()
        except:
            print("Ошибка TTS, продолжаю работу")
    
    def listen(self):
        if self.speech_mode:
            try:
                with self.microphone as source:
                    print("Слушаю...")
                    audio = self.recognizer.listen(source, timeout=8, phrase_time_limit=8)
                    
                print("Распознаю...")
                command = self.recognizer.recognize_google(audio, language='ru-RU')
                print(f"Услышал: {command}")
                return command.lower()
                
            except sr.UnknownValueError:
                print("Не понял")
                return ""
            except sr.RequestError:
                print("Ошибка сети")
                return ""
            except sr.WaitTimeoutError:
                print("Тишина")
                return ""
            except KeyboardInterrupt:
                raise
        else:
            return input("Команда: ").lower()
    
    def execute_program(self, program_name):
        try:
            if program_name in self.programs:
                cmd = self.programs[program_name]
                subprocess.Popen(cmd, shell=True)
                self.speak(f"Запускаю {program_name}")
                return True
            else:
                # Пробуем запустить как есть
                subprocess.Popen(program_name, shell=True)
                self.speak(f"Пытаюсь запустить {program_name}")
                return True
        except Exception as e:
            self.speak(f"Не могу запустить {program_name}")
            return False
    
    def open_website(self, site_name):
        try:
            if site_name in self.websites:
                webbrowser.open(self.websites[site_name])
                self.speak(f"Открываю {site_name}")
            else:
                webbrowser.open(f"https://{site_name}.com")
                self.speak(f"Пытаюсь открыть {site_name}")
        except:
            self.speak(f"Не могу открыть {site_name}")
    
    def get_system_info(self):
        try:
            cpu = psutil.cpu_percent(interval=1)
            memory = psutil.virtual_memory().percent
            return f"Процессор загружен на {cpu}%, память на {memory}%"
        except:
            return "Не могу получить информацию о системе"
    
    def smart_response(self, command):
        responses = {
            'как дела': 'У меня все отлично! Готов помочь!',
            'что умеешь': 'Могу запускать программы, открывать сайты, делать заметки, отвечать на вопросы!',
            'привет': 'Привет! Рад вас слышать!',
            'спасибо': 'Пожалуйста! Всегда рад помочь!',
            'кто ты': f'Я {self.name} - ваш голосовой ассистент!',
            'погода': 'Для погоды нужен API ключ, но могу открыть сайт погоды',
            'новости': 'Открываю новостной сайт'
        }
        
        for key, response in responses.items():
            if key in command:
                return response
        
        return "Интересно! Чем еще могу помочь?"
    
    def process_command(self, command):
        if not command or self.name.lower() not in command:
            return True
    
        command = command.replace(self.name.lower(), "").strip()
        print(f"Обрабатываю команду: '{command}'")
        
        try:
            # Время и дата
            if "время" in command:
                time_now = datetime.datetime.now().strftime("%H:%M")
                self.speak(f"Сейчас {time_now}")
                
            elif "дата" in command:
                date_now = datetime.datetime.now().strftime("%d %B %Y")
                self.speak(f"Сегодня {date_now}")
            
            # Заметки
            elif "запиши" in command:
                note = command.replace("запиши", "").strip()
                if note:
                    self.notes.append(note)
                    self.save_notes()
                    self.speak(f"Записал: {note}")
                else:
                    self.speak("Что записать?")
                    
            elif "заметки" in command:
                if self.notes:
                    self.speak("Ваши заметки:")
                    for i, note in enumerate(self.notes, 1):
                        self.speak(f"{i}. {note}")
                else:
                    self.speak("Заметок нет")
                    
            elif "очисти заметки" in command:
                self.notes.clear()
                self.save_notes()
                self.speak("Заметки очищены")
            
            # Запуск программ
            elif "запусти" in command:
                program = command.replace("запусти", "").strip()
                self.execute_program(program)
                
            # Открытие сайтов - исправляем логику
            elif "открой" in command and "youtube" in command:
                self.open_website("youtube")
                
            elif "открой" in command and "сайт" in command:
                site = command.replace("открой", "").replace("сайт", "").strip()
                self.open_website(site)
                
            elif "открой" in command:
                site = command.replace("открой", "").strip()
                self.open_website(site)
                
            # Поиск
            elif "найди" in command or "поищи" in command:
                query = command.replace("найди", "").replace("поищи", "").strip()
                if query:
                    webbrowser.open(f"https://google.com/search?q={query}")
                    self.speak(f"Ищу {query}")
                    
            # Системная информация - исправляем
            elif "состояние" in command or "состояния" in command:
                info = self.get_system_info()
                self.speak(info)
                
            # Вопросы и ответы
            elif "как" in command and "играть" in command and "minecraft" in command:
                self.speak("В Майнкрафт нужно добывать ресурсы, строить и выживать! Открываю гайд")
                webbrowser.open("https://google.com/search?q=как+играть+в+minecraft+гайд")
            
            # Выход
            elif any(word in command for word in ['выключись', 'пока', 'до свидания', 'стоп']):
                self.speak("До свидания! Было приятно работать!")
                return False
            
            # Умные ответы
            else:
                response = self.smart_response(command)
                self.speak(response)
                
        except Exception as e:
            self.speak("Произошла ошибка, но я продолжаю работать")
            print(f"Ошибка: {e}")
        
        return True
    
    def run(self):
        self.speak(f"Привет! Я {self.name} - ваш умный голосовой ассистент!")
        self.speak("Могу запускать программы, открывать сайты, управлять системой!")
        
        if not self.speech_mode:
            print("Примеры: 'Звезда запусти телеграм', 'Звезда найди кошек'")
        
        try:
            while True:
                command = self.listen()
                if command and not self.process_command(command):
                    break
        except KeyboardInterrupt:
            print("\nВыход...")
            self.speak("До свидания!")

if __name__ == "__main__":
    assistant = SmartVoiceAssistant("Звезда")
    assistant.run()
