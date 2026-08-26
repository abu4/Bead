class TritVM:
    def __init__(self):
        self.stack=[]
        self.mem={}
        self.output=[]
        self.trace=[]

    @staticmethod
    def norm(v):
        if v < -1: return -1
        if v > 1: return 1
        return int(v)

    def run(self, code):
        for ins in code:
            self.trace.append(ins)
            parts=ins.split()
            op=parts[0]
            if op=='PUSH_TRIT': self.stack.append(int(parts[1]))
            elif op in {'ADD','SUB','MUL','MAX','MIN'}:
                b=self.stack.pop(); a=self.stack.pop()
                r={'ADD':a+b,'SUB':a-b,'MUL':a*b,'MAX':max(a,b),'MIN':min(a,b)}[op]
                self.stack.append(self.norm(r))
            elif op=='NOT': self.stack.append(-self.stack.pop())
            elif op=='STORE': self.mem[parts[1]]=self.stack.pop()
            elif op=='LOAD': self.stack.append(self.mem.get(parts[1],0))
            elif op=='PRINT': self.output.append(self.stack[-1] if self.stack else 0)
            else: raise ValueError(op)
        return self.output[-1] if self.output else (self.stack[-1] if self.stack else 0)
