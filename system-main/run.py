from app import create_app

app = create_app()

if __name__ == '__main__':
    app.run(debug=True, use_reloader=False)  # Flask 默认 5000 端口
