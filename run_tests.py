from speed_checker import check_speed


for speed in (0, 30, 100, 101):
	print(f"{speed} km/h: {check_speed(speed)}")