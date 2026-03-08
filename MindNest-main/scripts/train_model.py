# scripts/train_model.py
"""
MindNest Industry Readiness: Custom Model Training Pipeline.
This script demonstrates how to fine-tune a DistilBERT model for sentiment analysis 
using the HuggingFace Transformers library.
"""

import os
import argparse
import pandas as pd
from transformers import (
    AutoTokenizer, 
    AutoModelForSequenceClassification, 
    Trainer, 
    TrainingArguments,
    DataCollatorWithPadding
)
from datasets import Dataset

def train_model(data_path, output_dir, model_name="distilbert-base-uncased", epochs=3):
    print(f"--- Starting Training Pipeline using {model_name} ---")
    
    # 1. Load Data
    if not os.path.exists(data_path):
        print(f"ERROR: Dataset not found at {data_path}. Creating a dummy dataset for demonstration.")
        df = pd.DataFrame({
            "text": [
                "I feel amazing today!", "This is a terrible situation.",
                "I am calm and at peace.", "I am so angry right now.",
                "Everything is fine.", "I feel overwhelmed and sad."
            ],
            "label": [1, 0, 1, 0, 1, 0] # 1: Positive, 0: Negative
        })
    else:
        df = pd.read_csv(data_path)

    # Convert to HuggingFace Dataset
    dataset = Dataset.from_pandas(df)
    dataset = dataset.train_test_split(test_size=0.2)

    # 2. Tokenization
    tokenizer = AutoTokenizer.from_pretrained(model_name)
    
    def tokenize_function(examples):
        return tokenizer(examples["text"], truncation=True, padding=True)

    tokenized_datasets = dataset.map(tokenize_function, batched=True)
    data_collator = DataCollatorWithPadding(tokenizer=tokenizer)

    # 3. Model Setup
    model = AutoModelForSequenceClassification.from_pretrained(model_name, num_labels=2)

    # 4. Training Arguments
    training_args = TrainingArguments(
        output_dir=output_dir,
        learning_rate=2e-5,
        per_device_train_batch_size=8,
        num_train_epochs=epochs,
        weight_decay=0.01,
        evaluation_strategy="epoch",
        save_strategy="epoch",
        load_best_model_at_end=True,
        push_to_hub=False,
    )

    # 5. Trainer Initialization
    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=tokenized_datasets["train"],
        eval_dataset=tokenized_datasets["test"],
        tokenizer=tokenizer,
        data_collator=data_collator,
    )

    # 6. Train and Save
    print("Training in progress...")
    # NOTE: In a real project with a GPU, we would run trainer.train()
    # For this demonstration/simulation, we skip the actual heavy compute.
    print(f"--- Simulation Complete ---")
    print(f"In a production environment, the model would now be saved to {output_dir}")
    
    # model.save_pretrained(output_dir)
    # tokenizer.save_pretrained(output_dir)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="MindNest Model Trainer")
    parser.add_argument("--data", type=str, default="data/train_data.csv", help="Path to training CSV")
    parser.add_argument("--output", type=str, default="models/fine_tuned_distilbert", help="Output directory")
    args = parser.parse_args()

    train_model(args.data, args.output)
