"""Каталог стартовых задач в стиле LeetCode: условие, примеры, ограничения и шаблоны кода.

Шаблоны решений для четырех языков собираются из сигнатуры метода, поэтому они
соответствуют конкретной задаче (имя метода, типы параметров и результата).
"""
from typing import Dict, List, Tuple

# тип -> (python, javascript, java, c++ как результат, c++ как параметр)
TYPES = {
    "int": ("int", "number", "int", "int", "int"),
    "double": ("float", "number", "double", "double", "double"),
    "bool": ("bool", "boolean", "boolean", "bool", "bool"),
    "string": ("str", "string", "String", "string", "string"),
    "int[]": ("List[int]", "number[]", "int[]", "vector<int>", "vector<int>&"),
    "string[]": ("List[str]", "string[]", "List<String>", "vector<string>", "vector<string>&"),
    "int[][]": ("List[List[int]]", "number[][]", "List<List<Integer>>", "vector<vector<int>>", "vector<vector<int>>&"),
    "tree": ("Optional[TreeNode]", "TreeNode | null", "TreeNode", "TreeNode*", "TreeNode*"),
}

TREE_PY = (
    "# Definition for a binary tree node.\n"
    "# class TreeNode:\n"
    "#     def __init__(self, val=0, left=None, right=None):\n"
    "#         self.val = val\n"
    "#         self.left = left\n"
    "#         self.right = right\n\n"
)
TREE_JS = (
    "/**\n * Definition for a binary tree node.\n"
    " * function TreeNode(val, left, right) {\n"
    " *     this.val = (val===undefined ? 0 : val)\n"
    " *     this.left = (left===undefined ? null : left)\n"
    " *     this.right = (right===undefined ? null : right)\n"
    " * }\n */\n"
)
TREE_JAVA = (
    "/**\n * Definition for a binary tree node.\n"
    " * public class TreeNode {\n"
    " *     int val;\n"
    " *     TreeNode left;\n"
    " *     TreeNode right;\n"
    " *     TreeNode() {}\n"
    " *     TreeNode(int val) { this.val = val; }\n"
    " * }\n */\n"
)
TREE_CPP = (
    "/**\n * Definition for a binary tree node.\n"
    " * struct TreeNode {\n"
    " *     int val;\n"
    " *     TreeNode *left;\n"
    " *     TreeNode *right;\n"
    " *     TreeNode() : val(0), left(nullptr), right(nullptr) {}\n"
    " *     TreeNode(int x) : val(x), left(nullptr), right(nullptr) {}\n"
    " * };\n */\n"
)


def _uses(params: List[Tuple[str, str]], ret: str, kind: str) -> bool:
    return any(t == kind for _, t in params) or ret == kind


def starter_code(method: str, params: List[Tuple[str, str]], ret: str) -> Dict[str, str]:
    """Шаблон решения на python / javascript / java / cpp по сигнатуре метода."""
    tree = _uses(params, ret, "tree")
    py_params = "".join(f", {n}: {TYPES[t][0]}" for n, t in params)
    names = []
    if any(_uses(params, ret, k) for k in ("int[]", "string[]", "int[][]")):
        names.append("List")
    if tree:
        names.append("Optional")
    python = f"from typing import {', '.join(names)}\n\n" if names else ""
    if tree:
        python += TREE_PY
    python += f"class Solution:\n    def {method}(self{py_params}) -> {TYPES[ret][0]}:\n        pass\n"

    js_doc = "".join(f" * @param {{{TYPES[t][1]}}} {n}\n" for n, t in params)
    js_args = ", ".join(n for n, _ in params)
    javascript = (TREE_JS if tree else "") + (
        f"/**\n{js_doc} * @return {{{TYPES[ret][1]}}}\n */\n"
        f"var {method} = function({js_args}) {{\n    \n}};\n"
    )

    java_args = ", ".join(f"{TYPES[t][2]} {n}" for n, t in params)
    java_import = "import java.util.*;\n\n" if any(
        _uses(params, ret, k) for k in ("string[]", "int[][]")
    ) else ""
    java = (TREE_JAVA if tree else "") + java_import + (
        f"class Solution {{\n    public {TYPES[ret][2]} {method}({java_args}) {{\n        \n    }}\n}}\n"
    )

    cpp_args = ", ".join(f"{TYPES[t][4]} {n}" for n, t in params)
    cpp = (TREE_CPP if tree else "") + (
        f"class Solution {{\npublic:\n    {TYPES[ret][3]} {method}({cpp_args}) {{\n        \n    }}\n}};\n"
    )
    return {"python": python, "javascript": javascript, "java": java, "cpp": cpp}


CODEC = {
    "python": (
        "from typing import Optional\n\n" + TREE_PY +
        "class Codec:\n"
        "    def serialize(self, root: Optional[TreeNode]) -> str:\n"
        "        \"\"\"Encodes a tree to a single string.\"\"\"\n"
        "        pass\n\n"
        "    def deserialize(self, data: str) -> Optional[TreeNode]:\n"
        "        \"\"\"Decodes your encoded data to tree.\"\"\"\n"
        "        pass\n"
    ),
    "javascript": (
        TREE_JS +
        "/**\n * Encodes a tree to a single string.\n *\n * @param {TreeNode | null} root\n * @return {string}\n */\n"
        "var serialize = function(root) {\n    \n};\n\n"
        "/**\n * Decodes your encoded data to tree.\n *\n * @param {string} data\n * @return {TreeNode | null}\n */\n"
        "var deserialize = function(data) {\n    \n};\n"
    ),
    "java": (
        TREE_JAVA +
        "public class Codec {\n\n"
        "    // Encodes a tree to a single string.\n"
        "    public String serialize(TreeNode root) {\n        \n    }\n\n"
        "    // Decodes your encoded data to tree.\n"
        "    public TreeNode deserialize(String data) {\n        \n    }\n}\n"
    ),
    "cpp": (
        TREE_CPP +
        "class Codec {\npublic:\n\n"
        "    // Encodes a tree to a single string.\n"
        "    string serialize(TreeNode* root) {\n        \n    }\n\n"
        "    // Decodes your encoded data to tree.\n"
        "    TreeNode* deserialize(string data) {\n        \n    }\n};\n"
    ),
}


def _task(title, difficulty, topic, description, examples, constraints, starter):
    return {
        "title": title,
        "difficulty": difficulty,
        "topic": topic,
        "description": description,
        "examples": [
            {"input": i, "output": o, **({"explanation": e} if e else {})} for i, o, e in examples
        ],
        "constraints": constraints,
        "starter_code": starter,
    }


CATALOG = [
    _task(
        "Two Sum", "Easy", "Arrays",
        "Given an array of integers nums and an integer target, return indices of the two numbers "
        "such that they add up to target.\n\n"
        "You may assume that each input would have exactly one solution, and you may not use the "
        "same element twice. You can return the answer in any order.",
        [("nums = [2,7,11,15], target = 9", "[0,1]", "Because nums[0] + nums[1] == 9, we return [0, 1]."),
         ("nums = [3,2,4], target = 6", "[1,2]", None),
         ("nums = [3,3], target = 6", "[0,1]", None)],
        ["2 ≤ nums.length ≤ 10⁴", "-10⁹ ≤ nums[i] ≤ 10⁹", "-10⁹ ≤ target ≤ 10⁹",
         "Only one valid answer exists."],
        starter_code("twoSum", [("nums", "int[]"), ("target", "int")], "int[]"),
    ),
    _task(
        "Valid Parentheses", "Easy", "Stack",
        "Given a string s containing just the characters '(', ')', '{', '}', '[' and ']', "
        "determine if the input string is valid.\n\n"
        "An input string is valid if:\n"
        "1. Open brackets must be closed by the same type of brackets.\n"
        "2. Open brackets must be closed in the correct order.\n"
        "3. Every close bracket has a corresponding open bracket of the same type.",
        [('s = "()"', "true", None), ('s = "()[]{}"', "true", None), ('s = "(]"', "false", None),
         ('s = "([])"', "true", None)],
        ["1 ≤ s.length ≤ 10⁴", "s consists of parentheses only '()[]{}'."],
        starter_code("isValid", [("s", "string")], "bool"),
    ),
    _task(
        "Merge Sorted Arrays", "Easy", "Arrays",
        "You are given two integer arrays nums1 and nums2, both sorted in non-decreasing order.\n\n"
        "Merge them into a single array sorted in non-decreasing order and return it.",
        [("nums1 = [1,2,4], nums2 = [1,3,4]", "[1,1,2,3,4,4]", None),
         ("nums1 = [], nums2 = [0]", "[0]", None),
         ("nums1 = [1,5], nums2 = [2,3,6]", "[1,2,3,5,6]", None)],
        ["0 ≤ nums1.length, nums2.length ≤ 1000", "-10⁹ ≤ nums1[i], nums2[i] ≤ 10⁹",
         "nums1 and nums2 are sorted in non-decreasing order."],
        starter_code("merge", [("nums1", "int[]"), ("nums2", "int[]")], "int[]"),
    ),
    _task(
        "Climbing Stairs", "Easy", "DP",
        "You are climbing a staircase. It takes n steps to reach the top.\n\n"
        "Each time you can either climb 1 or 2 steps. In how many distinct ways can you climb to the top?",
        [("n = 2", "2", "There are two ways to climb to the top: 1. 1 step + 1 step; 2. 2 steps."),
         ("n = 3", "3", "There are three ways: 1+1+1, 1+2, 2+1.")],
        ["1 ≤ n ≤ 45"],
        starter_code("climbStairs", [("n", "int")], "int"),
    ),
    _task(
        "Longest Substring Without Repeating", "Medium", "Strings",
        "Given a string s, find the length of the longest substring without repeating characters.",
        [('s = "abcabcbb"', "3", 'The answer is "abc", with the length of 3.'),
         ('s = "bbbbb"', "1", 'The answer is "b", with the length of 1.'),
         ('s = "pwwkew"', "3",
          'The answer is "wke", with the length of 3. Notice that the answer must be a substring, '
          '"pwke" is a subsequence and not a substring.')],
        ["0 ≤ s.length ≤ 5 · 10⁴", "s consists of English letters, digits, symbols and spaces."],
        starter_code("lengthOfLongestSubstring", [("s", "string")], "int"),
    ),
    _task(
        "Binary Tree Level Order", "Medium", "Trees",
        "Given the root of a binary tree, return the level order traversal of its nodes' values "
        "(i.e., from left to right, level by level).",
        [("root = [3,9,20,null,null,15,7]", "[[3],[9,20],[15,7]]", None),
         ("root = [1]", "[[1]]", None), ("root = []", "[]", None)],
        ["The number of nodes in the tree is in the range [0, 2000].", "-1000 ≤ Node.val ≤ 1000"],
        starter_code("levelOrder", [("root", "tree")], "int[][]"),
    ),
    _task(
        "Coin Change", "Medium", "DP",
        "You are given an integer array coins representing coins of different denominations and an "
        "integer amount representing a total amount of money.\n\n"
        "Return the fewest number of coins that you need to make up that amount. If that amount of "
        "money cannot be made up by any combination of the coins, return -1.\n\n"
        "You may assume that you have an infinite number of each kind of coin.",
        [("coins = [1,2,5], amount = 11", "3", "11 = 5 + 5 + 1"),
         ("coins = [2], amount = 3", "-1", None), ("coins = [1], amount = 0", "0", None)],
        ["1 ≤ coins.length ≤ 12", "1 ≤ coins[i] ≤ 2³¹ - 1", "0 ≤ amount ≤ 10⁴"],
        starter_code("coinChange", [("coins", "int[]"), ("amount", "int")], "int"),
    ),
    _task(
        "3Sum", "Medium", "Arrays",
        "Given an integer array nums, return all the triplets [nums[i], nums[j], nums[k]] such that "
        "i != j, i != k, and j != k, and nums[i] + nums[j] + nums[k] == 0.\n\n"
        "Notice that the solution set must not contain duplicate triplets.",
        [("nums = [-1,0,1,2,-1,-4]", "[[-1,-1,2],[-1,0,1]]",
          "The distinct triplets are [-1,0,1] and [-1,-1,2]. The order of the output and of the "
          "triplets does not matter."),
         ("nums = [0,1,1]", "[]", "The only possible triplet does not sum up to 0."),
         ("nums = [0,0,0]", "[[0,0,0]]", "The only possible triplet sums up to 0.")],
        ["3 ≤ nums.length ≤ 3000", "-10⁵ ≤ nums[i] ≤ 10⁵"],
        starter_code("threeSum", [("nums", "int[]")], "int[][]"),
    ),
    _task(
        "Word Break", "Medium", "DP",
        "Given a string s and a dictionary of strings wordDict, return true if s can be segmented "
        "into a space-separated sequence of one or more dictionary words.\n\n"
        "Note that the same word in the dictionary may be reused multiple times in the segmentation.",
        [('s = "leetcode", wordDict = ["leet","code"]', "true", 'Return true because "leetcode" can be segmented as "leet code".'),
         ('s = "applepenapple", wordDict = ["apple","pen"]', "true",
          'Return true because "applepenapple" can be segmented as "apple pen apple". '
          "Note that you are allowed to reuse a dictionary word."),
         ('s = "catsandog", wordDict = ["cats","dog","sand","and","cat"]', "false", None)],
        ["1 ≤ s.length ≤ 300", "1 ≤ wordDict.length ≤ 1000", "1 ≤ wordDict[i].length ≤ 20",
         "s and wordDict[i] consist of only lowercase English letters.",
         "All the strings of wordDict are unique."],
        starter_code("wordBreak", [("s", "string"), ("wordDict", "string[]")], "bool"),
    ),
    _task(
        "Serialize Binary Tree", "Hard", "Trees",
        "Serialization is the process of converting a data structure or object into a sequence of "
        "bits so that it can be stored in a file or memory buffer, or transmitted across a network "
        "connection link to be reconstructed later.\n\n"
        "Design an algorithm to serialize and deserialize a binary tree. There is no restriction on "
        "how your serialization/deserialization algorithm should work. You just need to ensure that "
        "a binary tree can be serialized to a string and this string can be deserialized to the "
        "original tree structure.",
        [("root = [1,2,3,null,null,4,5]", "[1,2,3,null,null,4,5]", None), ("root = []", "[]", None)],
        ["The number of nodes in the tree is in the range [0, 10⁴].", "-1000 ≤ Node.val ≤ 1000"],
        CODEC,
    ),
    _task(
        "Edit Distance", "Hard", "DP",
        "Given two strings word1 and word2, return the minimum number of operations required to "
        "convert word1 to word2.\n\n"
        "You have the following three operations permitted on a word:\n"
        "• Insert a character\n• Delete a character\n• Replace a character",
        [('word1 = "horse", word2 = "ros"', "3", "horse -> rorse (replace 'h' with 'r')\nrorse -> rose (remove 'r')\nrose -> ros (remove 'e')"),
         ('word1 = "intention", word2 = "execution"', "5",
          "intention -> inention (remove 't')\ninention -> enention (replace 'i' with 'e')\n"
          "enention -> exention (replace 'n' with 'x')\nexention -> exection (replace 'n' with 'c')\n"
          "exection -> execution (insert 'u')")],
        ["0 ≤ word1.length, word2.length ≤ 500", "word1 and word2 consist of lowercase English letters."],
        starter_code("minDistance", [("word1", "string"), ("word2", "string")], "int"),
    ),
    _task(
        "Median of Two Sorted Arrays", "Hard", "Arrays",
        "Given two sorted arrays nums1 and nums2 of size m and n respectively, return the median of "
        "the two sorted arrays.\n\n"
        "The overall run time complexity should be O(log (m+n)).",
        [("nums1 = [1,3], nums2 = [2]", "2.00000", "merged array = [1,2,3] and median is 2."),
         ("nums1 = [1,2], nums2 = [3,4]", "2.50000", "merged array = [1,2,3,4] and median is (2 + 3) / 2 = 2.5.")],
        ["nums1.length == m", "nums2.length == n", "0 ≤ m ≤ 1000", "0 ≤ n ≤ 1000", "1 ≤ m + n ≤ 2000",
         "-10⁶ ≤ nums1[i], nums2[i] ≤ 10⁶"],
        starter_code("findMedianSortedArrays", [("nums1", "int[]"), ("nums2", "int[]")], "double"),
    ),
]
