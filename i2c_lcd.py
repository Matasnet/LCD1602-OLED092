from lcd_api import LcdApi
from machine import I2C
import time

# PCF8574 pin mapping
MASK_RS = 0x01
MASK_RW = 0x02
MASK_E  = 0x04
MASK_BACKLIGHT = 0x08

SHIFT_DATA = 4

class I2cLcd(LcdApi):
    def __init__(self, i2c, i2c_addr, num_lines, num_columns):
        self.i2c = i2c
        self.i2c_addr = i2c_addr
        self.backlight = MASK_BACKLIGHT
        super().__init__(num_lines, num_columns)
        self.init_lcd()

    def init_lcd(self):
        time.sleep_ms(20)

        self.hal_write_init_nibble(0x03)
        time.sleep_ms(5)
        self.hal_write_init_nibble(0x03)
        time.sleep_ms(1)
        self.hal_write_init_nibble(0x03)
        self.hal_write_init_nibble(0x02)

        self.hal_write_command(self.LCD_FUNCTION | self.LCD_FUNCTION_2LINES)
        self.hal_write_command(self.LCD_ON_CTRL | self.LCD_ON_DISPLAY)
        self.hal_write_command(self.LCD_ENTRY_MODE | self.LCD_ENTRY_INC)
        self.clear()

    def hal_write_init_nibble(self, nibble):
        byte = (nibble << SHIFT_DATA) & 0xF0
        self.hal_write_byte(byte)

    def hal_write_command(self, cmd):
        self.hal_write_byte((cmd & 0xF0))
        self.hal_write_byte(((cmd << 4) & 0xF0))

    def hal_write_data(self, data):
        self.hal_write_byte((data & 0xF0), rs=True)
        self.hal_write_byte(((data << 4) & 0xF0), rs=True)

    def hal_write_byte(self, byte, rs=False):
        data = byte
        if rs:
            data |= MASK_RS
        data |= self.backlight

        self.i2c.writeto(self.i2c_addr, bytes([data | MASK_E]))
        time.sleep_us(1)
        self.i2c.writeto(self.i2c_addr, bytes([data & ~MASK_E]))
        time.sleep_us(50)

    def backlight_on(self):
        self.backlight = MASK_BACKLIGHT
        self.i2c.writeto(self.i2c_addr, bytes([self.backlight]))

    def backlight_off(self):
        self.backlight = 0x00
        self.i2c.writeto(self.i2c_addr, bytes([self.backlight]))

