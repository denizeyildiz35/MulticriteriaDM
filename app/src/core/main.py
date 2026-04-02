import sys
import os
from PySide6.QtWidgets import QApplication
# 'src' dizinini path'e ekliyoruz ki 'ui' paketi bulunabilsin
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from ui.windows.Interface import GUI



if __name__ == "__main__":

    app = QApplication(sys.argv)
    
    # GUI sınıfından bir örneğin (instance) oluşturulması
    panel = GUI()
    
    # Oluşturulan pencerenin ekranda görünür hale getirilmesi
    panel.show()
    
    # Uygulamanın olay döngüsünün (event loop) başlatılması ve çıkış kodunun sisteme iletilmesi
    sys.exit(app.exec())