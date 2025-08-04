import tensorflow as tf
from tensorflow.keras import layers, models
from tensorflow.keras.datasets import cifar10
from tensorflow.keras.utils import to_categorical
import matplotlib.pyplot as plt
import numpy as np
import cv2


class Model:

    def adjust_image_height(image:np.ndarray,target_height:int):

        original_height,original_width = image.shape

        scale_factor = target_height / original_height #How much to shrink the image

        new_width = int(original_width*scale_factor)

        resized_image = cv2.resize(image,(new_width,target_height),interpolation=cv2.INTER_LINEAR)

        return resized_image
    

    def convolution_layer():
        conv_layer = tf.keras.layers.Conv2D(
            filters=64,
            kernel_size = (3,3),
            strides=(1,1),
            padding='valid',
            activation='relu',
            kernel_initializer='glorot_uniform'
                )
    
    def get_cnn_model(input_shape=(32,None,1)):
        inputs = tf.keras.Input(shape = input_shape)

        x = layers.Conv2D(64,kernel_size=3,padding='same')(inputs)
        x = layers.Batchnormalization()(x)
        x = layers.ReLU()(x)
        x = layers.MaxPooling2D(pool_size = (2,2))(x)

        x = layers.Conv2D(128, kernel_size=3, padding='same')(x)
        x = layers.BatchNormalization()(x)
        x = layers.ReLU()(x)
        x = layers.MaxPooling2D(pool_size=(2, 2))(x)  # H/4, W/4

        x = layers.Conv2D(256, kernel_size=3, padding='same')(x)
        x = layers.BatchNormalization()(x)
        x = layers.ReLU()(x)

        x = layers.Conv2D(256, kernel_size=3, padding='same')(x)
        x = layers.BatchNormalization()(x)
        x = layers.ReLU()(x)
        x = layers.MaxPooling2D(pool_size=(2, 1))(x)  # H/8, W/4

        x = layers.Conv2D(512, kernel_size=3, padding='same')(x)
        x = layers.BatchNormalization()(x)
        x = layers.ReLU()(x)
        x = layers.MaxPooling2D(pool_size=(2, 1))(x)  # H/16, W/4

        x = layers.Conv2D(512, kernel_size=(2, 1), padding='valid')(x)  # H = 1
        x = layers.ReLU()(x)  # shape: [B, 1, W', 512]

        x = tf.squeeze(x, axis=1)

        return models.Model(inputs, x, name="CNN_Model")