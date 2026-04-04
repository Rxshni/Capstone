<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>Airline Dynamic Pricing Project</title>
</head>
<body>

  <h1>Airline Dynamic Pricing using Machine Learning</h1>

  <p>
    This project presents a comparative analysis of machine learning and deep learning models 
    (XGBoost, LSTM, and Transformer) for predicting optimal airline ticket prices 
    based on demand, competition, and external factors.
  </p>

  <hr>

  <h2>Project Objective</h2>
  <p>
    To develop a dynamic pricing system that predicts optimal airline ticket prices 
    by leveraging historical data, demand signals, and market conditions.
  </p>

  <h2>Dataset</h2>
  <ul>
    <li>Synthetic dataset simulating real-world airline pricing</li>
    <li>Includes 60-day booking window per flight</li>
    <li>Features include demand, competition, seasonality, and risk factors</li>
  </ul>

  <h3>Key Features</h3>
  <ul>
    <li>Days to departure</li>
    <li>Base price & competitor price</li>
    <li>Event intensity & holiday indicators</li>
    <li>Google trends & social sentiment</li>
    <li>Weather risk & airport congestion</li>
    <li>Price elasticity & demand strength</li>
  </ul>

  <h2>Models Used</h2>
  <ul>
    <li><b>XGBoost</b> – Gradient boosting model</li>
    <li><b>LSTM</b> – Time-series deep learning model</li>
    <li><b>Transformer</b> – Attention-based sequence model</li>
  </ul>

  <h2>Methodology</h2>
  <ol>
    <li>Data generation and preprocessing</li>
    <li>Feature engineering and encoding</li>
    <li>Train-validation-test split</li>
    <li>Hyperparameter tuning using Optuna</li>
    <li>Model training and evaluation</li>
  </ol>

  <h2>📈 Evaluation Metrics</h2>
  <ul>
    <li>RMSE (Root Mean Squared Error)</li>
    <li>MSE (Mean Squared Error)</li>
    <li>R² Score</li>
  </ul>

  <h2>Results</h2>
  <p>
    XGBoost outperformed LSTM and Transformer models with the highest accuracy 
    and lowest prediction error, demonstrating strong capability in handling 
    structured tabular data.
  </p>

  <h2>Tech Stack</h2>
  <ul>
    <li>Python</li>
    <li>Pandas, NumPy</li>
    <li>Scikit-learn</li>
    <li>XGBoost</li>
    <li>TensorFlow / PyTorch</li>
    <li>Optuna</li>
  </ul>

  <h2>How to Run</h2>
  <ol>
    <li>Clone the repository</li>
    <li>Install dependencies</li>
    <li>Run the dataset generation script</li>
    <li>Train models using provided notebooks/scripts</li>
  </ol>

  <h2>Conclusion</h2>
  <p>
    The project demonstrates that tree-based models like XGBoost can outperform 
    deep learning models for structured pricing datasets, while LSTM and Transformer 
    capture temporal patterns effectively.
  </p>

  <hr>

  <h2>⚠️ Note on Notebook Rendering</h2>
<p>
Some Jupyter notebooks may show an <b>"Invalid Notebook"</b> error on GitHub preview 
due to metadata issues (commonly related to widget states). This does not affect 
the actual code or functionality.
</p>
<p>
If you encounter this issue:
</p>
<ul>
  <li>Download the notebook and open it in Google Colab or Jupyter Notebook</li>
  <li>Or use the "Open in Colab" option for proper rendering</li>
</ul>

  <p>⭐ If you found this useful, consider giving it a star!</p>

</body>
</html>
