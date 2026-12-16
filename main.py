import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st

import setup
import filtering as ft

datarent05, datarent21, meanrent = setup.setup()
# begining of filtering
ft.filter(datarent05)
ft.filter(datarent21)
ft.filter(meanrent)


