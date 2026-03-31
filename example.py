import pandas as pd

def normalize(text):
    if pd.isna(text):
        return ""
    return " ".join(str(text).upper().split())

df = pd.read_csv("fujistu.csv")

# Helper columns for internal validation
df["B_norm"] = df["B"].apply(normalize)
df["C_norm"] = df["C"].apply(normalize)
df["server_norm"] = df["server_description"].apply(normalize)

def get_b_status(row):
    b_value = row["B_norm"]
    server = row["server_norm"]

    if b_value == "":
        return "Missing"
    elif b_value in server:
        return "Matched"
    else:
        return "Not Matched"

def get_c_status(row):
    c_value = row["C_norm"]
    server = row["server_norm"]

    if c_value == "":
        return "Missing"
    elif c_value in server:
        return "Matched"
    else:
        return "Not Matched"

df["B_Status"] = df.apply(get_b_status, axis=1)
df["C_Status"] = df.apply(get_c_status, axis=1)

# Remove helper columns before saving output
df.drop(columns=["B_norm", "C_norm", "server_norm"], inplace=True)

df.to_csv("validated_output.csv", index=False)
print("Output file created: validated_output.csv")