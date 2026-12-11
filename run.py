from flask import Flask

# Definizione la funzuioone che costruisce l'applicazione Flask
def create_app():
    app = Flask(__name__) # Creazione dell'applicazione
    
    # Diciamo a Flask di ukilizzare la configurazione contenuta nel file config.py con la classe DevelopmentConfig
    app.config.from_object("config.DevelopmentConfig")

    # Creazione della route principale dell'applicazione
    @app.route("/")
    def home(): 
        return """
                    <h1> SmartDesk </h1>
                    <p> Applicazione web per la gestione di un sistema di prenotazione scrivanie </p>
            """
               
    # Restituisce l'oggetto Flask
    return app  
    

if __name__ == "__main__":
    app = create_app()

    app.run(
        host="127.0.0.1", # indirizzo IP locale
        port=8800, # porta su cui l'applicazione sarà in ascolto
        debug=True # abilita la modalità di debug
        ) # localhost:8800
    
# per avviare il progetto (python run.py) non usare flask --app run run 