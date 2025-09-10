import re
from flask import Flask, request, render_template

app = Flask(__name__)

def analizar_lexico(codigo):
    token_specs = [
        ('NUMERO',          r'\d+'),
        ('IDENTIFICADOR',   r'[a-zA-Z_]\w*'),
        ('SIMBOLO',         r'<=|>=|==|!=|\+\+|--|[=+\-*/;(),{}]'),
        ('ESPACIO',         r'\s+'),
        ('DESCONOCIDO',     r'.'),
    ]
    
    regex_tokens = '|'.join(f'(?P<{pair[0]}>{pair[1]})' for pair in token_specs)
    
    palabras_reservadas = {'for', 'while', 'if'}
    tokens = []

    for match in re.finditer(regex_tokens, codigo):
        tipo = match.lastgroup
        lexema = match.group()

        if tipo == 'ESPACIO':
            continue
        
        if tipo == 'IDENTIFICADOR' and lexema.lower() in palabras_reservadas:
            tipo = 'PALABRA_RESERVADA'

        tokens.append({
            "tipo": tipo, 
            "lexema": lexema
        })
            
    return tokens

@app.route('/', methods=['GET', 'POST'])
def index():
    resultado = []
    codigo = ""
    resumen = {
        "PR": 0, "ID": 0, "Simb": 0, "Num": 0, "Total": 0
    }

    if request.method == 'POST':
        codigo = request.form['codigo']
        if codigo:
            resultado = analizar_lexico(codigo)

            for token in resultado:
                if token["tipo"] == "PALABRA_RESERVADA":
                    resumen["PR"] += 1
                elif token["tipo"] == "IDENTIFICADOR":
                    resumen["ID"] += 1
                elif token["tipo"] == "SIMBOLO":
                    resumen["Simb"] += 1
                elif token["tipo"] == "NUMERO":
                    resumen["Num"] += 1
            
            resumen["Total"] = len(resultado)
    
    return render_template('index.html', 
                           resultado=resultado, 
                           codigo=codigo, 
                           resumen=resumen)

if __name__ == '__main__':
    app.run(debug=True)