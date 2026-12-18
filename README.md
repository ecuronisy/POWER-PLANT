# POWER-PLANT

Flask REST API that calculates merit-order power plant load allocation using `pandas`.

## Architecture

1. **Input (`POST /power`):** Receives a JSON payload containing target `load`, fuel costs (`gas`, `kerosine`, `co2`, `wind%`), and available `powerplants`.
2. **Merit-Order Calculation:**
   - Computes unit generation cost based on fuel price and plant efficiency (`gas / efficiency`, `kerosine / efficiency`, `0` for wind).
   - Allocates wind turbines first according to `wind%` and subtracts that output from the total `load`.
   - Distributes the remaining load greedily across thermal plants sorted by lowest unit cost up to each plant's `pmax`.
3. **Output:** Returns a JSON array with the allocated power (`p`) for each plant (`201 Created`).

## Usage

1. Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   # Windows (Git Bash)
   source .venv/Scripts/activate
   # Linux / macOS
   source .venv/bin/activate
   ```

2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Run the API:

   ```bash
   python main.py
   ```

4. Send a `POST` request with `payload.json` to `http://127.0.0.1:8888/power`:

   ```bash
   curl -X POST [http://127.0.0.1:8888/power](http://127.0.0.1:8888/power) \
     -H "Content-Type: application/json" \
     -d @payload.json
   ```

![POST request example in Postman](images/post.png)
