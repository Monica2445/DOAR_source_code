The code shared here is intended to help reproduce the results of our paper, "面向蜻蜓拓扑的在线自适应路由及故障自愈技术" submitted to CJC. It primarily includes code for creating topology and routing functionality in Booksim. This work proposes a Distributed On-fly Adaptive Routing (DOAR) algorithm that rapidly collects local and global channel congestion information, alleviates congestion, and prioritizes paths with fewer hops.

## Download
You can also clone the source code directly from booksim official: https://github.com/booksim/booksim2.git

## Install flex & bison

Both flex and bison are tools used to develop programming languages ​​and tools, and they are often used together to create complex text processing programs such as compilers, interpreters, and other types of language processing tools.

```
> sudo apt-get install flex
> sudo apt-get install bison
```

## Compile Booksim

Enter the src directory to compile

```
> cd Booksim2.0/src
> make
```

## Example 1

After compiling, you can do a simple test by running:

```
./booksim /home/zhwang/cjc/Booksim2.0/src/configs/DOAR/DOAR_test/dragonflynew_uniform_DOAR.conf
```

## Going further
We can generate the configuration files required for testing based on the sample configuration files in：

```
Booksim2.0/src/configs/DOAR/DOAR_test directory
```

## Example 2 

Run a set of example files

```
cd /Booksim2.0/
python3 run_example.py 
```

## Finally

Finally, we can reproduce the results according to the generated configuration file and the script file in the script folder