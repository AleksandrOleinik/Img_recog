import tensorflow as tf
from tensorflow.keras import layers

class PositionalEmbedding(layers.Layer):
    def __init__(self, sequence_length, embedding_dim):
        super().__init__()
        self.pos_emb = layers.Embedding(input_dim=sequence_length, output_dim=embedding_dim)

    def call(self, x):
        seq_len = tf.shape(x)[1]
        positions = tf.range(start=0, limit=seq_len, delta=1)
        return x + self.pos_emb(positions)
    
class Encoder(layers.Layer):

    def __init__(self, embedding_dim, num_heads, ff_dim, dropout=0.1):
        super().__init__()
        self.attention = layers.MultiHeadAttention(num_heads=num_heads, key_dim=embedding_dim)
        self.ffn = tf.keras.Sequential([
                layers.Dense(ff_dim, activation="relu"),
                layers.Dense(embedding_dim)
            ])
        self.layernorm1 = layers.LayerNormalization(epsilon=1e-6)
        self.layernorm2 = layers.LayerNormalization(epsilon=1e-6)
        self.dropout1 = layers.Dropout(dropout)
        self.dropout2 = layers.Dropout(dropout)

    def call(self, inputs, training=False):
        attn_output = self.attention(inputs, inputs)
        attn_output = self.dropout1(attn_output, training=training)
        out1 = self.layernorm1(inputs + attn_output)

        ffn_output = self.ffn(out1)
        ffn_output = self.dropout2(ffn_output, training=training)
        return self.layernorm2(out1 + ffn_output)

class CTCLossLayer(layers.Layer):
    
    def __init__(self, num_classes, **kwargs):
        super().__init__(**kwargs)
        self.num_classes = num_classes

    def call(self, inputs):
        y_pred, labels, input_length, label_length = inputs

        input_length = tf.squeeze(input_length, axis=-1)
        label_length = tf.squeeze(label_length, axis=-1)

        loss = tf.nn.ctc_loss(
            labels=labels,
            logits=y_pred,
            label_length=label_length,
            logit_length=input_length,
            logits_time_major=False,
            blank_index=self.num_classes - 1
        )
        self.add_loss(tf.reduce_mean(loss))
        return y_pred

class Decoder():
    def decode_predictions(self, pred):
  
        input_len = tf.fill([tf.shape(pred)[0]], tf.shape(pred)[1])
        decoded, log_prob = tf.nn.ctc_greedy_decoder(
            tf.transpose(pred, [1, 0, 2]), input_len
        )
        dense_decoded = tf.sparse.to_dense(decoded[0], default_value=-1)
        return dense_decoded.numpy()
