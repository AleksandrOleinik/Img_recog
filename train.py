import tensorflow as tf
from tensorflow.keras import layers, models
import numpy as np
from transformer import PositionalEmbedding, Encoder, CTCLossLayer
from cnn import CnnModel


input_height = 32
max_sequence_length = 100  # max width after CNN and positional embedding
embedding_dim = 512
num_heads = 8
ff_dim = 2048
num_classes = 28  # e.g. 26 letters + space + blank for CTC


cnn_model = CnnModel.get_cnn_model(input_shape=(input_height, None, 1))


image_input = cnn_model.input  # shape: (batch, 32, width, 1)

x = cnn_model.output  # shape: (batch, seq_len, embedding_dim)


x = PositionalEmbedding(sequence_length=max_sequence_length, embedding_dim=embedding_dim)(x)


x = Encoder(embedding_dim=embedding_dim, num_heads=num_heads, ff_dim=ff_dim)(x)

logits = layers.Dense(num_classes)(x)


labels = layers.Input(shape=(None,), dtype=tf.int32, name='labels')          # Sparse labels for training
input_length = layers.Input(shape=(1,), dtype=tf.int32, name='input_length') # Length of CNN+Transformer output sequence
label_length = layers.Input(shape=(1,), dtype=tf.int32, name='label_length') # Length of ground truth labels

ctc_loss = CTCLossLayer(num_classes=num_classes)([logits, labels, input_length, label_length])


model = models.Model(
    inputs=[image_input, labels, input_length, label_length],
    outputs=ctc_loss,
    name='OCR_Model'
)


model.compile(optimizer='adam')

model.summary()

batch_size = 2
dummy_width = 120 
dummy_images = np.random.rand(batch_size, input_height, dummy_width, 1).astype(np.float32)


dummy_labels = np.array([[1, 2, 3], [4, 5, 6]], dtype=np.int32)
dummy_label_length = np.array([[3], [3]], dtype=np.int32)

dummy_input_length = np.array([[max_sequence_length], [max_sequence_length]], dtype=np.int32)

model.fit(
    x=[dummy_images, dummy_labels, dummy_input_length, dummy_label_length],
    y=None,
    batch_size=batch_size,
    epochs=2
)