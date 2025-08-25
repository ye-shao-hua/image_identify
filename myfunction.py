import numpy as np
import matplotlib.pyplot as plt     #用于画图
import matplotlib.image as mpimg    #用于读取图像

def edge_extract(file_name, save_name):
    # 给出函数的路径名称和保存名称即可，例如：edge_extract("A-1_crop35.png","a.png")
    # 注意：若文件在同一路径下，则可直接写文件名称，否则需要带上相对路径
    
    ### 读取图像，转化为二值图像
    image = mpimg.imread(file_name)    #读取图像，存储为numpy数组类型
    rows, cols, dims = image.shape      #获得图像三个维度数据
    gray_image = 0.2989 * image[:,:,0] + 0.5870 * image[:,:,1] + 0.1140 * image[:,:,2]  #将图像转化为灰度图

    """
    # 测试，使用时将test.png 换为female.png
    plt.subplot(1,2,1)      #绘制灰度图像
    plt.imshow(gray_image, cmap = 'gray')   
    #gray_image = gray_image.astype(np.uint8)
    threshold = 0.5         #二值化阈值
    binary_image = (gray_image > threshold) 
    plt.subplot(1,2,2)      #绘制二值图像
    plt.imshow(binary_image, cmap='grey')
    plt.show()
    print(f"行数：{rows}, 列数{cols}, 维度{dims}")
    # over
    """

    threshold = 0.5         #二值化阈值
    binary_image = (gray_image > threshold) # 获得二值图像数组，0为黑，1为白

    ### 判断中心模式

    # 粗判断
    center = 0  # 用于存放中心模式，这里为方便后续逻辑，不按左右上下顺序规定
                # 1：右
                # 2：左
                # 3：下
                # 4：上
    left = 0; right = 0; up =0; down = 0;   # 判断每个边缘跳变次数计数器，用于判断中心位于哪个边缘

    for i in range(rows):   # 左右计数
        if i == 0:
            continue;
        else:
            if binary_image[i,10] != binary_image[i - 1, 10]:
                left = left + 1
            if binary_image[i,cols - 10] != binary_image[i - 1, cols - 10]:
                right = right + 1
    for i in range(cols):   # 上下计数
        if i == 0:
            continue
        else:
            if binary_image[10, i] != binary_image[10, i - 1]:
                up = up + 1
            if binary_image[rows - 10, i] != binary_image[rows - 10, i - 1]:
                down =  down + 1

    center = [left,right,up,down].index(min([left,right,up,down])) + 1  # 赋中心值，表明中心在哪个方向

    # 细致判断

    sort = sorted([left,right,up,down])     # 排序数组
    if (sort[1] - sort[0]) < 5:             # 最小两个边差距小于5，认为图像不规律，需要重新判断 
        print("不规律")
        if center == 1 or center == 2:      # 左右模式
            dx = np.zeros(rows-1)         # 用于存偏移量
            middle_index = int(cols/2)          # 首先将索引值放到中间
            if binary_image[0, middle_index] == 1:        # 如果中间为白色，找到白线左边界
                while True:
                    if binary_image[0,middle_index - 1] == 0:   # 白线左边界退出
                        break
                    else:
                        middle_index = middle_index - 1         # 否则继续左找到左边界
            else:                                         # 否则为黑色的话，向右寻找左边界
                while True:
                    if binary_image[0, middle_index + 1] == 1:  # 后一个就是白色，则mi加一
                        middle_index = middle_index + 1
                        break
                    else:
                        middle_index = middle_index + 1
            print(f'中间白线左边界为：{middle_index}')
            edge_index = middle_index
            for i in range(rows - 1):       # 计算每向下走一行，白线偏移多少，用于后续计算斜率
                if binary_image[i + 1, edge_index] == 1:     # 下一行对应位置为白色
                    while True:             # 寻找到下一行左边界
                        if binary_image[i + 1, edge_index - 1] == 0:     # 如果下一行为左边界，则退出
                            break
                        else:                                           # 如果下一行不为左边界，则继续左找
                            edge_index = edge_index - 1
                            dx[i] = dx[i] - 1
                else:                                       # 下一行对应位置为黑色 
                    while True:             # 寻找下一行左边界
                        if binary_image[i + 1, edge_index + 1 ] == 1:   # 下一行右边为白色
                            edge_index = edge_index + 1                 # 边界计数右移
                            dx[i] = dx[i] + 1                           # 偏移量+1
                            break                                       # 找到边界退出循环
                        else:                                           # 继续右移寻找边界
                            edge_index = edge_index + 1
                            dx[i] = dx[i] + 1
            #print(dx)
            dx_front = dx[0:int((rows - 1)/2)]
            dx_back = dx[int((rows - 1)/2):(rows - 1)]
            '''
            print(dx_front)
            print(dx_back)
            '''
            print(sum(dx_front))
            print(sum(dx_back))

            if sum(dx_front) > sum(dx_back):
                center = 2
            else:
                center = 1

        else:   # 上下模式
            dy = np.zeros(cols-1)         # 用于存偏移量
            middle_index = int(rows/2)          # 首先将索引值放到中间
            if binary_image[middle_index,0] == 1:        # 如果中间为白色，找到白线上边界
                while True:
                    if binary_image[middle_index - 1, 0] == 0:   # 白线上边界退出
                        break
                    else:
                        middle_index = middle_index - 1         # 否则继续上找到上边界
            else:                                        # 如果不为白色，向下移动寻找到白色上边界
                while True:
                    if binary_image[middle_index + 1, 0] == 1:
                        middle_index = middle_index + 1
                        break
                    else:
                        middle_index = middle_index + 1
            print(f'中间白线上边界为：{middle_index}')
            edge_index = middle_index
            for i in range(cols - 1):       # 计算每向后走一列，白线偏移多少，用于后续计算斜率
                if binary_image[edge_index, i + 1] == 1:     # 下一列对应位置为白色
                    while True:             # 寻找到下一列上边界
                        if binary_image[edge_index - 1, i + 1] == 0:     # 如果下一列为上边界，则退出
                            break
                        else:                                           # 如果下一列不为上边界，则继续上找
                            edge_index = edge_index - 1
                            dy[i] = dy[i] - 1
                else:                                       # 下一列对应位置为黑色 
                    while True:             # 寻找下一行左边界
                        if binary_image[edge_index + 1, i + 1] == 1:   # 下一列下边为白色
                            edge_index = edge_index + 1                 # 边界计数下移
                            dy[i] = dy[i] + 1                           # 偏移量+1
                            break                                       # 找到边界退出循环
                        else:                                           # 继续下移寻找边界
                            edge_index = edge_index + 1
                            dy[i] = dy[i] + 1
            #print(dy)
            dy_front = dy[0:int((cols - 1)/2)]
            dy_back = dy[int((cols - 1)/2):(rows - 1)]
            '''
            print(dy_front)
            print(dy_back)
            print(sum(dy_front))
            print(sum(dy_back))
            '''
            if sum(dy_front) > sum(dy_back):
                center = 4
            else:
                center = 3

    '''
    # 测试部分，输出上下左右的值与索引
    print(left)         # 输出四个方向颜色跳变次数，
    print(right)        # 若相对方向两个数非常接近，
    print(up)           # 则说明中心不在此方向，
    print(down)         # 若相对方向数不接近，则中心点在数较小的方向
    # print([left,right,up,down].index(min([left,right,up,down])) + 1)    # 中心值

    #center = [left,right,up,down].index(min([left,right,up,down])) + 1  # 赋中心值，表面中心在哪个方向
    if center == 1:
        print("中心点在右边")
    elif center == 2:
        print("中心点在左边")
    elif center == 3:
        print("中心点在下边")
    elif center == 4:
        print("中心点在上边")

    print(f"行数：{rows}, 列数{cols}, 维度{dims}")
    '''

    ### 根据中心模式处理数组

    # 全部化成中心在左边的形式
    if center == 2:     # 若在中心在左边，不变
        reverse_binary_image = binary_image
    elif center == 1:   # 中心在右边，则列取反
        reverse_binary_image = [row[::-1] for row in binary_image]
    elif center == 4:   # 中心在上
        reverse_binary_image = [[row[i] for row in binary_image] for i in range(len(binary_image[0]))]
    else:
        reverse_binary_image = binary_image[::-1]
        reverse_binary_image = [[row[i] for row in reverse_binary_image] for i in range(len(reverse_binary_image[0]))]

    '''
    plt.subplot(1,2,1)
    plt.imshow(binary_image,cmap = 'gray')
    plt.subplot(1,2,2)
    plt.imshow(reverse_binary_image,cmap = 'gray')
    plt.show()
    '''

    # 提取白线外边缘
    reverse_rows = len(reverse_binary_image)
    reverse_cols = len(reverse_binary_image[0])

    '''
    print(reverse_rows)
    print(reverse_cols)
    '''

    reverse_result = np.zeros((reverse_rows,reverse_cols))

    for i in range(reverse_rows-1):
        for j in range(reverse_cols-1):
            if reverse_binary_image[i][j] == 1 and reverse_binary_image[i][j + 1] == 0:
                reverse_result[i][j] = 1
    '''
    plt.imshow(reverse_result,cmap = 'gray')
    plt.show()
    '''

    # 最后将结果按照方向转回原形式
    if center == 2:
        result = reverse_result
    elif center == 1:
        result = [row[::-1] for row in reverse_resule]
    elif center == 4:   
        result = [[row[i] for row in reverse_result] for i in range(len(reverse_result[0]))]
    else:
        result = [[row[i] for row in reverse_result] for i in range(len(reverse_result[0]))]
        result = result[::-1]
    '''
    plt.subplot(1,2,1)
    plt.imshow(binary_image,cmap = "gray")
    plt.subplot(1,2,2)
    plt.imshow(result,cmap = "gray")
    plt.show()
    '''

    plt.imshow(result,cmap='gray')
    plt.savefig(save_name,format = 'png',dpi=1000)

