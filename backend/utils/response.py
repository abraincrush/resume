def success_response(data=None, msg="操作成功", status=200):
    """
    返回成功响应
    """
    response = {
        "status": status,
        "msg": msg
    }
    if data is not None:
        response["data"] = data
    return response

def error_response(msg="操作失败", status=400):
    """
    返回错误响应
    """
    return {
        "status": status,
        "msg": msg
    } 