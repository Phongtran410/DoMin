from gui_game import Node  # chỉ để type hinting


class DisjointSet:
    """Cấu trúc dữ liệu Disjoint-set triển khai với union by rank và path compression.
    Các node trong trường hợp này là tuple chứa tọa độ hàng & cột."""

    def __init__(self):
        self.parent = {}  # theo dõi node cha của mỗi node
        self.rank = {}  # theo dõi rank của mỗi node
        self.representatives = set()  # theo dõi các đại diện trong forest
        # self.sizes = {}  # theo dõi kích thước của mỗi disjoint-set (theo đại diện)
        self.count = 0  # theo dõi số lượng disjoint-set trong forest

    def forest_size(self) -> int:
        """Trả về số lượng disjoint-set trong forest"""
        return self.count

    def exists(self, node: Node) -> bool:
        """Kiểm tra node có tồn tại trong forest không"""
        return node in self.parent

    def is_representative(self, node: Node) -> bool:
        """Kiểm tra node có phải đại diện của disjoint-set không"""
        return node in self.representatives

    def get_representatives(self) -> set[Node]:
        """Trả về tất cả các đại diện trong disjoint-set forest"""
        return self.representatives

    def new(self, node: Node):
        """Thêm node mới bằng cách tạo disjoint-set chứa node mới và thêm vào forest"""
        self.parent[node] = node  # đặt node cha của node là chính nó (đại diện)
        self.rank[node] = 0  # khởi tạo rank của node là 0
        self.representatives.add(node)  # node mới bắt đầu là đại diện
        # self.sizes[node] = 1  # khởi tạo kích thước disjoint-set mới là 1
        self.count += 1  # tăng số lượng disjoint-set trong forest

    # path compression (nén đường)
    def find(self, node: Node) -> Node:
        """Tìm và trả về đại diện của disjoint set chứa node"""
        # theo con trỏ cha cho đến khi đạt đến đại diện của set
        if self.parent[node] != node:
            # đặt cha của node thành đại diện, nén đường đi
            self.parent[node] = self.find(self.parent[node])
        return self.parent[node]

    # union by rank (hợp nhất theo rank)
    def union(self, nodeA: Node, nodeB: Node) -> bool:
        """Thực hiện union trên các disjoint-set của các node và trả về union có thành công không"""
        reprA, reprB = self.find(nodeA), self.find(nodeB)  # lấy đại diện của mỗi node

        # nếu cùng đại diện thì đã cùng disjoint-set
        if reprA == reprB:
            return False  # union không thành công
        # hợp vào disjoint-set của A vì nó có rank cao hơn
        elif self.rank[reprA] > self.rank[reprB]:
            self.parent[reprB] = reprA  # B.parent -> A
            self.representatives.remove(reprB)  # B mất tư cách đại diện
            # self.sizes[reprA] += self.sizes[reprB]  # kết hợp kích thước B vào A
            # self.sizes.pop(reprB)  # xóa kích thước B vì không còn là đại diện
        # hợp vào disjoint-set của B vì nó có rank cao hơn
        elif self.rank[reprB] > self.rank[reprA]:
            self.parent[reprA] = reprB  # A.parent -> B
            self.representatives.remove(reprA)  # A mất tư cách đại diện
            # self.sizes[reprB] += self.sizes[reprA]  # kết hợp kích thước A vào B
            # self.sizes.pop(reprA)  # xóa kích thước A vì không còn là đại diện
        # nếu rank bằng nhau, hợp vào disjoint-set của A và tăng rank
        else:
            self.parent[reprB] = reprA  # B.parent -> A
            self.representatives.remove(reprB)  # B mất tư cách đại diện
            self.rank[reprA] += 1
            # self.sizes[reprA] += self.sizes[reprB]  # kết hợp kích thước B vào A
            # self.sizes.pop(reprB)  # xóa kích thước B vì không còn là đại diện

        self.count -= 1  # giảm số lượng disjoint-set
        return True  # union thành công
