class Utente:
    def __init__(self, nome, email, id=None):
        self.id = id
        self.nome = nome
        self.email = email

    def mostra_informazioni(self):
        print(f"ID: {self.id}")
        print(f"Nome: {self.nome}")
        print(f"Email: {self.email}")
    
    def valida_email(email):
        # converte l'email in minuscolo
        email = email.strip().lower()
        
        if "@" not in email:
            raise ValueError("📧Email non valida.")
        
        if "." in email: #.split("@")[-1:]:
            return email.strip().lower()
        else:
            raise ValueError("Dominio email non valido.")
    # select * from Utente where id = 1
    def trovare_utente(id: int) -> str:
        return None


verifica = Utente.valida_email(email=" MARIO@EMAIL.IT ")
# print(verifica)


# Creazione dell'ogeeto
utente1 = Utente("Mario Rossi", "mario.rossi@gmail.com", id=15)


print("=" *90)

# Richiamo il mio metodo per mostrare le informazioni dell'utente
# utente1.mostra_informazioni()


# Creazione di una classe per per gestire i Ticket 
class Ticket:
    def __init__(
        self, 
        oggteto, 
        descrizione, 
        categoria="GENERALE",
        urgenza=3,
        stato = "APERTO"
        ):
        
        self.oggteto     = oggteto
        self.descrizione = descrizione
        self.categoria   = categoria
        self.urgenza     = urgenza
        self.stato       = stato
        
    def chiudi_tiket(self):
        self.stato = "CHIUSO"
        
    
    def mostra_ticket(self):
        print(f"Oggetto: {self.oggteto}")
        print(f"Descrizione: {self.descrizione}")
        print(f"Stato: {self.stato}")
        
    def valida_tiket(stato):
        stati_consentiti = [ "APERTO", "CHIUSO", "IN_LAVORAZIONE"]
        
        stato = stato.strip().upper()
        
        if stato not in stati_consentiti:
            return "Stato de tiket non valido."
        
        return stato

    def valida_urgenza(urgenza):
        if not 1 <= urgenza <= 5:
              return "Valore di urgenza non valido. Deve essere compreso tra 1 e 5."
          
        return urgenza


# Funzione Type Hints
    # def calcolca_urgenza(urgenza: int) -> int:
    #     return urgenza * 2



def  visualizza_tickt(ticket: list[str]) -> None:
    for elemento in ticket:
        print("\n=>", elemento)
        


# print(Ticket.valida_tiket("Aperto"))
# print(Ticket.valida_tiket("chiuso"))


# print(Ticket.valida_urgenza(4))  
# print(Ticket.valida_urgenza(8))  


        
t1 = Ticket(
    "Problema con la stampante", 
    "La stampante non stampa",
    "APERTO"
    )

# t1.mostra_ticket()
print("\nCategoria: ", t1.categoria)
print("Urgenza: ",t1.urgenza)
print(f"Stato iniziale: {t1.stato}")

t1.chiudi_tiket()


print(f"\nNuovo stato: {t1.stato}")