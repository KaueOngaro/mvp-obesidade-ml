# Balança Inteligente: MVP de Machine Learning

MVP da sprint **Qualidade de Software, Segurança e Sistemas Inteligentes** (Pós-graduação em Engenharia de Software, PUC-Rio).

A aplicação estima o **nível de obesidade** de uma pessoa (7 classes, de "Abaixo do peso" a "Obesidade grau III") a partir de dados físicos, hábitos alimentares e rotina, usando um modelo de *machine learning* treinado com o scikit-learn.

[![Abrir no Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/KaueOngaro/mvp-obesidade-ml/blob/main/notebook/MVP_Obesidade_ML.ipynb)

**Vídeo de apresentação:** COLE_AQUI_O_LINK_DO_VIDEO

## Estrutura

```
mvp-obesidade-ml/
├── notebook/
│   └── MVP_Obesidade_ML.ipynb   # criação do modelo (Google Colab)
├── api/                         # back-end Flask
│   ├── app.py                   # rotas da API
│   ├── ml/
│   │   ├── modelo.py            # carga do modelo e predição
│   │   └── validacao.py         # validação dos dados de entrada
│   ├── ml_model/
│   │   ├── obesity_pipeline.pkl # modelo exportado pelo notebook
│   │   ├── golden_test.csv      # conjunto de teste usado pelo PyTest
│   │   └── model_info.json      # metadados do modelo
│   ├── tests/
│   │   ├── test_modelo.py       # testes de desempenho do modelo
│   │   └── test_api.py          # testes das rotas
│   └── requirements.txt
├── front/                       # front-end HTML, CSS e JavaScript
│   ├── index.html
│   ├── styles.css
│   └── script.js
└── data/
    └── obesity_dataset.csv      # cópia do dataset original (UCI)
```

## Dataset

[Estimation of obesity levels based on eating habits and physical condition](https://archive.ics.uci.edu/dataset/544), do UCI Machine Learning Repository: 2.111 registros, 16 atributos e 7 classes. O notebook carrega os dados diretamente pela URL do UCI.

## Modelo

Foram comparados **KNN, Árvore de Classificação, Naive Bayes e SVM**, cada um com três tratamentos de escala (original, padronização e normalização), usando pipelines, validação cruzada estratificada de 10 partições e `GridSearchCV`.

| Modelo otimizado | Acurácia (validação cruzada) | Acurácia (teste) | F1 macro (teste) |
|---|---|---|---|
| **SVM** (padronização, C=1000, gamma=0.01) | **0,964** | **0,969** | **0,968** |
| Árvore de Classificação | 0,947 | 0,964 | 0,963 |
| KNN | 0,930 | 0,923 | 0,917 |
| Naive Bayes | 0,655 | 0,658 | 0,646 |

O modelo escolhido (SVM) foi exportado como um pipeline único (pré-processamento + classificador), carregado pelo back-end.

## Como executar

Pré-requisito: Python 3.10 ou superior.

### Back-end

```bash
cd api
python -m venv venv
venv\Scripts\activate            # Windows
# source venv/bin/activate       # Linux/Mac
pip install -r requirements.txt
python app.py
```

A API sobe em `http://127.0.0.1:5000`.

| Método | Rota | Descrição |
|---|---|---|
| GET | `/api/health` | Verifica se a API está no ar |
| GET | `/api/modelo` | Algoritmo, métricas e versões do modelo em uso |
| POST | `/api/predicao` | Recebe os dados de uma pessoa e devolve a classe prevista |

Exemplo de corpo para `POST /api/predicao`:

```json
{
  "Gender": "Male", "Age": 30, "Height": 1.75, "Weight": 95,
  "family_history_with_overweight": "yes", "FAVC": "yes", "FCVC": 2, "NCP": 3,
  "CAEC": "Sometimes", "SMOKE": "no", "CH2O": 2, "SCC": "no",
  "FAF": 1, "TUE": 1, "CALC": "Sometimes", "MTRANS": "Automobile"
}
```

Resposta:

```json
{ "classe": "Obesity_Type_I", "descricao": "Obesidade grau I", "imc": 31.0 }
```

### Front-end

Com o back-end rodando, abra o arquivo `front/index.html` no navegador.

## Testes automatizados

```bash
cd api
pytest -v
```

O arquivo `tests/test_modelo.py` avalia o modelo no conjunto de teste (dados que ele nunca viu no treino) e **reprova** o modelo se ele não atingir os requisitos de desempenho:

| Métrica | Mínimo exigido | Por quê |
|---|---|---|
| Acurácia | 0,93 | As classes são balanceadas, então a acurácia é representativa |
| F1 macro | 0,93 | Dá o mesmo peso a todas as classes |
| Recall de cada classe | 0,85 | Nenhum nível pode ser ignorado pelo modelo |

Para testar um **modelo candidato** antes de substituir o atual:

```bash
MODEL_PATH=caminho/do/candidato.pkl pytest tests/test_modelo.py
```

Se algum teste falhar, o candidato não deve ser implantado.

## Segurança e privacidade

Os dados tratados são dados pessoais sensíveis de saúde (LGPD, art. 11). Práticas adotadas e recomendadas:

- **Minimização:** só são pedidos os atributos que o modelo usa, sem nome, CPF ou e-mail. As predições não são armazenadas nem registradas em log.
- **Validação de entrada no back-end:** valores fora do domínio de treino e categorias desconhecidas são rejeitados com erro 400.
- **Anonimização:** caso dados sejam guardados para retreino, remover identificadores, generalizar quase-identificadores (faixas de idade, peso e altura arredondados) e aplicar técnicas como k-anonimato.
- **Integridade do modelo:** arquivos `pickle`/`joblib` podem executar código ao serem carregados. Só carregue modelos de origem confiável e, em produção, confira o hash SHA-256 do arquivo.
- **Portão de qualidade:** os testes de desempenho impedem a implantação de um modelo pior.

A reflexão completa está na seção 13 do notebook.

## Aviso

Projeto acadêmico. O resultado é uma estimativa estatística e não substitui avaliação médica.
