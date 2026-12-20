@ Due to the way mks4agb (Nintendo's tool) works, key split table labels can
@ appear before the actual start of the key split table data. If you look at
@ the first keysplit table (keysplit_piano), you'll notice it's offset backwards
@ by 36 bytes. This is because the key split tables don't map instruments
@ for the entire note range (0-127)--they only map subsets, and the upper
@ and lower ranges aren't necessarily 0 or 127.
@
@ For example if a key split table maps an note range of 10-20, then the key
@ split table label will be offset 10 bytes before the actual key split data
@ begins. Therefore, the notes naturally map to the key split table without
@ any extra offset calculation.

keysplit piano, 36
	split 0, 55
	split 1, 70
	split 2, 91
	split 3, 108

keysplit strings, 36
	split 0, 69
	split 1, 81
	split 2, 108

keysplit trumpet, 36
	split 0, 66
	split 1, 84
	split 2, 108

keysplit tuba, 24
	split 0, 42
	split 1, 108

keysplit french_horn, 36
	split 0, 66
	split 1, 108

@ Dreamed Wishes: All-Instrument Patch (Fire Red) key splits
keysplit dw_celesta, 0
	split 0, 83
	split 1, 89
	split 2, 90
	split 3, 99
	split 4, 103
	split 5, 128

keysplit dw_choir, 0
	split 0, 65
	split 1, 86
	split 2, 88
	split 3, 89
	split 4, 128

@ Dreamed Wishes: key splits de la canción de Mundo Distorsión (ROM Fire Red)
keysplit dw_md_v6, 0
	split 0, 7
	split 8, 8
	split 0, 68
	split 1, 80
	split 2, 128

keysplit dw_md_v8, 0
	split 0, 7
	split 8, 8
	split 0, 72
	split 1, 128

keysplit dw_md_v9, 0
	split 0, 7
	split 8, 8
	split 0, 68
	split 1, 128

keysplit dw_md_v23, 0
	split 0, 7
	split 8, 8
	split 0, 66
	split 1, 75
	split 2, 84
	split 3, 128

keysplit dw_md_v24, 0
	split 0, 7
	split 8, 8
	split 0, 70
	split 1, 78
	split 2, 128

keysplit dw_md_v25, 0
	split 0, 7
	split 8, 8
	split 0, 49
	split 1, 58
	split 2, 128

keysplit dw_md_v32, 0
	split 0, 7
	split 8, 8
	split 0, 54
	split 1, 63
	split 2, 128

keysplit dw_md_v33, 0
	split 0, 7
	split 8, 8
	split 0, 70
	split 1, 77
	split 2, 128

keysplit dw_md_v35, 0
	split 0, 7
	split 8, 8
	split 0, 66
	split 1, 75
	split 2, 82
	split 3, 128

keysplit dw_md_v36, 0
	split 0, 7
	split 8, 8
	split 0, 46
	split 1, 54
	split 2, 128
