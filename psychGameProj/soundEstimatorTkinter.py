### TKinter-Based Sound Estimator for the users.  
import pygame
import random
import tkinter as tk

class volumeSelectorWindow(tk.Toplevel):
    def __init__(self, master, soundFile):
        super().__init__(master)
        pygame.mixer.init()
        self.sound=pygame.mixer.Sound(soundFile)
        self.selectedValue=None

        ### general
        self.title("Match the Volume of the Sound You Have Just Heard")
        self.geometry("750x750")

        ### Slider settings; initially set to a random level
        tk.Label(self,text="Adjust Sound Level:").pack(pady=(15,15))
        self.slider=tk.Scale(self,from_=0,to=100,orient=tk.HORIZONTAL,length=220)
        self.slider.set(random.randint(0,100))
        self.slider.pack(pady=5)

        ### Frame to hold buttons side-by-side
        buttonFrame=tk.Frame(self)
        buttonFrame.pack(pady=20)

        ### Def play sound button
        self.playButton=tk.Button(buttonFrame,text="Play Sound",width=12,command=self.playSound)
        self.playButton.pack(side=tk.LEFT,padx=10)

        ### Def confirm button
        self.confirmButton=tk.Button(buttonFrame,text="Confirm Volume",width=12,command=self.confirmSelection)
        self.confirmButton.pack(side=tk.LEFT,padx=10)

    ### Actually play the noise in question
    def playSound(self):
        volume=self.slider.get()/100.0
        self.sound.set_volume(volume)
        self.sound.play()

    ### Command for Confirm Selection Button
    def confirmSelection(self):
        self.selectedValue=self.slider.get()
        pygame.mixer.quit()
        self.destroy()

    def run(self):
        self.grab_set()
        self.wait_window()
        return self.selectedValue ### return the selected value for comparison.

if __name__== '__main__':
    fileName='psychTestSound.mp3'
    selectorWindow = volumeSelectorWindow(fileName)
    finalValue=selectorWindow.run()
    print(f"Final Value Confirmed is: {finalValue}")
    
        
