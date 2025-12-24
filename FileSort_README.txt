12/24/25
Aidan Weigel
FileSort


FileSort does exactly what it says on the tin, it sorts files! Simply choose a folder to organize and click 'Run' to organize the entire folder. 
If you don't like the change, you can press 'restore previous configuration' to revert all changes! It has some other features too, so please
feel free to explore the application, and if you have any suggestions for an upgrade, don't hesitate to comment on my github page! Thank you.

This PC assistance tool can be compiled to a 
windows or mac application via pyinstaller.





To build the application, please copy and paste the following code wherever your FileSort.py file has been placed. 
Make sure you have installed python and pyinstaller!


pyinstaller --onefile --windowed --strip --clean  --exclude-module numpy  --exclude-module matplotlib  --exclude-module pandas  --exclude-module scipy  --exclude-module email  --exclude-module socket  --exclude-module ssl  --exclude-module tkinter.ttk  --exclude-module tkinter.font  --exclude-module logging  --exclude-module urllib3  --exclude-module asyncio  --exclude-module sqlite3  --exclude-module sqlite  FileSort.py