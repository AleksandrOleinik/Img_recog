import os
import json
import numpy as np
import cv2
import tensorflow as tf
from tensorflow.keras import layers, models, optimizers
from tensorflow.keras.callbacks import EarlyStopping, ReduceLROnPlateau, ModelCheckpoint
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split

from cnn import CnnModel
from transformer import PositionalEmbedding, Encoder, CTCLossLayer, Decoder

class OCRTrainer:
    def __init__(self, data_path="saved_output/", mapping_file="mapped_pages_data.json"):
        self.data_path = data_path
        self.mapping_file = mapping_file
        self.char_to_num = {}
        self.num_to_char = {}
        self.max_seq_length = 0
        self.image_height = 32
        
    def create_character_mapping(self, texts):
        """Create character to number mapping for CTC loss"""
        all_chars = set()
        for text in texts:
            all_chars.update(text)
        
       
        sorted_chars = sorted(list(all_chars))
        
        
        self.char_to_num = {char: idx for idx, char in enumerate(sorted_chars)}
        self.num_to_char = {idx: char for char, idx in self.char_to_num.items()}
        
        
        blank_idx = len(sorted_chars)
        self.char_to_num[''] = blank_idx  # blank token
        self.num_to_char[blank_idx] = ''
        
        return len(self.char_to_num)
    
    def load_and_preprocess_data(self):
        """Load images and texts from the mapped data"""

        with open(self.mapping_file, 'r', encoding='utf-8') as f:
            mapping_data = json.load(f)
        
        images = []
        texts = []
        
        print("Loading data")
        for page, lines in mapping_data.items():
            for line_file, text in lines.items():
                if text.strip():
                    image_path = os.path.join(self.data_path, page, line_file)
                    
                    if os.path.exists(image_path):
                        img = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
                        if img is not None:
                            img = CnnModel.adjust_image_height(img, self.image_height)
                            img = img.astype(np.float32) / 255.0
                            # Add channel dimension
                            img = np.expand_dims(img, axis=-1)
                            
                            images.append(img)
                            texts.append(text.strip())
        
        print(f"Loaded {len(images)} samples")
        
        vocab_size = self.create_character_mapping(texts)
        print(f"Vocabulary size: {vocab_size}")
        print(f"Characters: {list(self.char_to_num.keys())}")
        
        self.max_seq_length = max(len(text) for text in texts)
        print(f"Max sequence length: {self.max_seq_length}")
        
        return images, texts, vocab_size
    
    def encode_text(self, text):
        """Encode text to numbers"""
        return [self.char_to_num[char] for char in text if char in self.char_to_num]
    
    def pad_sequences(self, sequences, max_len):
        """Pad sequences to same length"""
        padded = np.zeros((len(sequences), max_len), dtype=np.int32)
        lengths = []
        
        for i, seq in enumerate(sequences):
            seq_len = min(len(seq), max_len)
            padded[i, :seq_len] = seq[:seq_len]
            lengths.append(seq_len)
            
        return padded, np.array(lengths)
    
    def pad_images(self, images):
        """Pad images to same width"""
        max_width = max(img.shape[1] for img in images)
        
        padded_images = []
        input_lengths = []
        
        for img in images:
            h, w, c = img.shape
            
            time_steps = w // 4
            input_lengths.append(time_steps)
            
            padded = np.zeros((h, max_width, c), dtype=np.float32)
            padded[:, :w, :] = img
            padded_images.append(padded)
        
        return np.array(padded_images), np.array(input_lengths)
    
    def create_model(self, vocab_size):
        """Create the complete OCR model"""
        cnn_model = CnnModel.get_cnn_model(input_shape=(self.image_height, None, 1))
        
        cnn_output_dim = 512 
        
        embedding_dim = 256
        num_heads = 8
        ff_dim = 512
        num_transformer_layers = 4
    
        inputs = tf.keras.Input(shape=(self.image_height, None, 1), name='image')
        
        cnn_features = cnn_model(inputs)  # Output shape: (batch, width/4, 512)
        
        x = layers.Dense(embedding_dim)(cnn_features)
        
        x = PositionalEmbedding(sequence_length=1000, embedding_dim=embedding_dim)(x)
        
        for i in range(num_transformer_layers):
            x = Encoder(embedding_dim=embedding_dim, num_heads=num_heads, ff_dim=ff_dim)(x)
    
        outputs = layers.Dense(vocab_size, activation='softmax', name='predictions')(x)
        
        model = models.Model(inputs, outputs, name='OCR_Model')
        
        return model
    
    def create_training_model(self, prediction_model, vocab_size):
        """Create model with CTC loss for training"""
        
        images = tf.keras.Input(shape=(self.image_height, None, 1), name='images')
        labels = tf.keras.Input(shape=(None,), name='labels', dtype='int32')
        input_length = tf.keras.Input(shape=(1,), name='input_length', dtype='int32')
        label_length = tf.keras.Input(shape=(1,), name='label_length', dtype='int32')
        
        
        predictions = prediction_model(images)
        
        
        ctc_loss = CTCLossLayer(num_classes=vocab_size)([predictions, labels, input_length, label_length])
        
        training_model = models.Model(
            inputs=[images, labels, input_length, label_length],
            outputs=ctc_loss,
            name='OCR_Training_Model'
        )
        
        return training_model, prediction_model
    
    def train(self, epochs=100, batch_size=16, validation_split=0.2):
        """Train the OCR model"""

        images, texts, vocab_size = self.load_and_preprocess_data()
        
        encoded_texts = [self.encode_text(text) for text in texts]
        
        padded_images, input_lengths = self.pad_images(images)
        
        padded_texts, label_lengths = self.pad_sequences(encoded_texts, self.max_seq_length)
        
        input_lengths = input_lengths.reshape(-1, 1)
        label_lengths = label_lengths.reshape(-1, 1)
        
        indices = np.arange(len(padded_images))
        train_idx, val_idx = train_test_split(indices, test_size=validation_split, random_state=42)
        
        train_images = padded_images[train_idx]
        train_texts = padded_texts[train_idx]
        train_input_lengths = input_lengths[train_idx]
        train_label_lengths = label_lengths[train_idx]
    
        val_images = padded_images[val_idx]
        val_texts = padded_texts[val_idx]
        val_input_lengths = input_lengths[val_idx]
        val_label_lengths = label_lengths[val_idx]
        
        print(f"Training samples: {len(train_images)}")
        print(f"Validation samples: {len(val_images)}")
        
        print("Creating model")
        prediction_model = self.create_model(vocab_size)
        training_model, prediction_model = self.create_training_model(prediction_model, vocab_size)
        
        print("Model summary:")
        prediction_model.summary()
        
        training_model.compile(
            optimizer=optimizers.Adam(learning_rate=0.001),
        )
        
        callbacks = [
            EarlyStopping(patience=15, restore_best_weights=True, monitor='val_loss'),
            ReduceLROnPlateau(factor=0.5, patience=5, min_lr=1e-7, monitor='val_loss'),
            ModelCheckpoint(
                'best_ocr_model.weights.h5',
                save_best_only=True,
                monitor='val_loss',
                save_weights_only=True
            )
        ]
        
        train_data = {
            'images': train_images,
            'labels': train_texts,
            'input_length': train_input_lengths,
            'label_length': train_label_lengths
        }
        
        val_data = {
            'images': val_images,
            'labels': val_texts,
            'input_length': val_input_lengths,
            'label_length': val_label_lengths
        }
        

        train_targets = np.zeros((len(train_images),))
        val_targets = np.zeros((len(val_images),))
        
        print("Starting training")
        history = training_model.fit(
            x=train_data,
            y=train_targets,
            validation_data=(val_data, val_targets),
            batch_size=batch_size,
            epochs=epochs,
            callbacks=callbacks,
            verbose=1
        )
        
        prediction_model.save_weights('final_ocr_model.weights.h5')
        
        mappings = {
            'char_to_num': self.char_to_num,
            'num_to_char': self.num_to_char,
            'vocab_size': vocab_size,
            'max_seq_length': self.max_seq_length,
            'image_height': self.image_height
        }
        
        with open('char_mappings.json', 'w', encoding='utf-8') as f:
            json.dump(mappings, f, ensure_ascii=False, indent=2)
        
        
        self.plot_training_history(history)
        
        return prediction_model, history
    
    def plot_training_history(self, history):
        """Plot training history"""
        plt.figure(figsize=(12, 4))

        plt.subplot(1, 2, 1)
        plt.plot(history.history['loss'], label='Training Loss')
        plt.plot(history.history['val_loss'], label='Validation Loss')
        plt.title('Model Loss')
        plt.xlabel('Epoch')
        plt.ylabel('Loss')
        plt.legend()

        plt.subplot(1, 2, 2)
        lr_key = None
        possible_lr_keys = ['lr', 'learning_rate', 'LearningRateScheduler']

        for key in possible_lr_keys:
            if key in history.history:
                lr_key = key
                break
            
        if lr_key:
            plt.plot(history.history[lr_key], label='Learning Rate')
            plt.title('Learning Rate')
            plt.xlabel('Epoch')
            plt.ylabel('Learning Rate')
            plt.yscale('log')
            plt.legend()
        else:
            plt.text(0.5, 0.5, f'No LR history found.\nAvailable keys:\n{list(history.history.keys())}', 
                    ha='center', va='center', transform=plt.gca().transAxes)
            plt.title('Learning Rate History Not Available')

        plt.tight_layout()
        plt.savefig('training_history.png')
        plt.show()

def main():

    trainer = OCRTrainer()
    
    model, history = trainer.train(
        epochs=100,
        batch_size=8,
        validation_split=0.2
    )
    
    print("Training completed")
    print("Model saved as: final_ocr_model.weights.h5")
    print("Character mappings saved as: char_mappings.json")

if __name__ == "__main__":
    main()