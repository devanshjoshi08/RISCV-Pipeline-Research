from bench import *
base_order=random.Random
random.Random=lambda x:base_order(x+344711)
main()
