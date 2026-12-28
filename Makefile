bridge: bridge.c
	$(CC) -Wall -Wextra -O2 bridge.c -o bridge $$(pkg-config --cflags --libs libimobiledevice-1.0 libplist-2.0)
