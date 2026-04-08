import heapq

def heappop(heap):
    if not heap:
        raise IndexError("empty!")
    '''
    return:pop the smallest number in the list
    '''
    return heapq.heappop(heap)

def heappush(heap,item):
    '''
    heap:the list you want to find the smallest number
    item:input the number into list
    return:pop the smallest number in the list
    '''
    
    heapq.heappush(heap,item)