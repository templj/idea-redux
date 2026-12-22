Public Class TeensyControl
    Dim WithEvents SerialPort As New IO.Ports.SerialPort
    Dim selPort As String
    Dim baudRate As Integer = 9600

    Private WithEvents timer1 As New Windows.Forms.Timer
    'Private temperatures As New List(Of DataPoint)
    Private temperatures As New List(Of Double)
    Private setTemperature As New List(Of Point)
    Private heatCool As New List(Of Point)
    Private Rand As New Random(Now.Millisecond)
    Private Count As Single
    Public currentTemperature As Single
    Public currentSetTemperature As Single
    Public currentHeatCool As Integer
    Public currentSetPar As Integer


    Private Sub TeensyControl_load(ByVal sender As System.Object, ByVal e As System.EventArgs)
        'RefreshPorts()
        'SPSetup()
        'SerialPort.BaudRate = baudRate
        'SerialPort.PortName = "COM3"
        'SerialPort.Encoding = System.Text.Encoding.ASCII
        'SerialPort.Handshake = IO.Ports.Handshake.None
        'SerialPort.DataBits = 8
        'SerialPort.StopBits = 1
        'SerialPort.Parity = IO.Ports.Parity.None
        'SerialPort.NewLine = Constants.vbNewLine
        'SerialPort.WriteTimeout = 30
        'SerialPort.WriteBufferSize = 10

        currentSetTemperature = 25

        'SerialPort.NewLine =
        RefreshPorts()
        set_temperature()
        If Timer2.Enabled = False Then
            set_temperature()
            Timer2.Interval = Int(dataIntervalText.Text)
            Timer2.Enabled = True
            startTeesnyButton.Text = "Click to Stop"
        End If        '        SerialPort.Open()
        '       txtSerialText.AppendText("opened")

    End Sub

    Private Sub btnSend_Click(ByVal sender As System.Object, ByVal e As System.EventArgs) Handles btnSend.Click
        'If SerialPort.IsOpen Then
        '    '
        'txtSendData.Text)
        '    SerialPort.Write(txtSendData.Text)
        'Else

        If Not SerialPort.IsOpen Then
            SerialPort.BaudRate = baudRate
            SerialPort.PortName = selPort
            SerialPort.Encoding = System.Text.Encoding.ASCII
            'SerialPort.Handshake = IO.Ports.Handshake.None
            SerialPort.DataBits = 8
            SerialPort.StopBits = 1
            SerialPort.Parity = IO.Ports.Parity.None
            'SerialPort.NewLine = Constants.vbNewLine
            'SerialPort.WriteTimeout = 10
            'SerialPort.ReadTimeout = 1000
            'SerialPort.WriteBufferSize = 1000
            'SerialPort.RtsEnable = False
            'SerialPort.ReceivedBytesThreshold = 1
            'SerialPort.DtrEnable = False
            'SerialPort.
            '            SerialPort.BreakState = True


            SerialPort.Open()
        End If


        '        Threading.Thread.Sleep(300)
        '            SPSetup()

        '        SerialPort.DiscardOutBuffer()

        '       txtSerialText.AppendText("*")
        Dim sendText As String = txtSendData.Text & Constants.vbCr
        'SerialPort.Write(Chr(1) & Chr(90) & Chr(48) & Chr(57) & Chr(48))
        SerialPort.Write(sendText)
        'Threading.Thread.Sleep(100)
        'txtSerialText.AppendText(SerialPort.BytesToWrite & Constants.vbCrLf)

        'Line("hello+") 'txtSendData.Text)
        '        SerialPort.Write("?")
        'SerialPort.DiscardOutBuffer()
        'SerialPort.Close()


        '        txtSerialText.AppendText(SerialPort.ReadLine())


        'SerialPort.re()
    End Sub

    Private Sub ConnectSerial()
        'Try
        '    SerialPort.BaudRate = baudRate
        '    SerialPort.PortName = selPort
        '    SerialPort.Open()
        'Catch
        '    SerialPort.Close()
        'End Try
    End Sub

    Delegate Sub myMethodDelegate(ByVal [text] As String)
    Dim myD1 As New myMethodDelegate(AddressOf myShowStringMethod)

    Sub myShowStringMethod(ByVal myString As String)
        Dim dataType() As String = myString.Split(":")
        txtSerialText.AppendText(myString & vbLf)
        If txtSerialText.TextLength > 1000 Then
            txtSerialText.Clear()
        End If
        Try
            If dataType(0) = "T" Then
                currentTemperature = dataType(1)
                currentTemperatureLabel.Text = Str(currentTemperature)
            End If
            If dataType(2) = "S" Then
                currentSetTemperature = dataType(3)
            End If
            If dataType(4) = "H" Then
                currentHeatCool = dataType(5)
                If currentHeatCool = 0 Then
                    heat_cool_indicator.ForeColor = Color.Red
                    heat_cool_indicator.Value = 1
                    cooling_status.Value = 0
                Else
                    heat_cool_indicator.Value = 0
                    cooling_status.ForeColor = Color.Blue

                    cooling_status.Value = 1
                End If

            End If
        Finally

        End Try


    End Sub


    Private Sub SerialPort_DataReceived(ByVal sender As Object, ByVal e As System.IO.Ports.SerialDataReceivedEventArgs) Handles SerialPort.DataReceived
        Dim str As String = SerialPort.ReadExisting
        'txtSerialText.AppendText(str)
        Invoke(myD1, str)
    End Sub

    Private Sub btnRefreshPorts_Click(ByVal sender As System.Object, ByVal e As System.EventArgs) Handles btnRefreshPorts.Click
        RefreshPorts()
    End Sub

    Private Sub RefreshPorts()
        txtPort.Items.Clear()
        For Each sp As String In My.Computer.Ports.SerialPortNames
            txtPort.Items.Add(sp)
        Next

        If txtPort.Items.Count > 0 Then
            txtPort.SelectedIndex = 0
            selPort = txtPort.Text
            For sp As Integer = 0 To txtPort.Items.Count - 1

                txtPort.SelectedIndex = sp
                If txtPort.Text = "COM4" Then
                    'selPort = txtPort.Text
                    txtPort.SelectedIndex = sp
                End If


            Next
        End If

    End Sub

    Private Sub btnClear_Click(ByVal sender As System.Object, ByVal e As System.EventArgs) Handles btnClear.Click
        txtSerialText.Text = String.Empty
    End Sub

    Private Sub btnExit_Click(ByVal sender As System.Object, ByVal e As System.EventArgs) Handles btnExit.Click
        Me.Close()
    End Sub

    Public Sub SPSetup()    'Serial Port Setup
        'On Error Resume Next
        'If SerialPort.IsOpen Then
        '    SerialPort.Close()
        'End If
        'SerialPort.PortName = selPort  ' "COM3"
        'SerialPort.BaudRate = baudRate
        'SerialPort.DataBits = 8
        'SerialPort.StopBits = IO.Ports.StopBits.One
        'SerialPort.Handshake = IO.Ports.Handshake.None
        'SerialPort.Parity = IO.Ports.Parity.None
        ''----->  Now change the Encoding to enable 8-bit communications:  <-----
        ''SerialPort.Encoding = System.Text.Encoding.GetEncoding(1252)
        'SerialPort.Open()
    End Sub

    Private Sub txtPort_SelectedIndexChanged(ByVal sender As System.Object, ByVal e As System.EventArgs) Handles txtPort.SelectedIndexChanged
        selPort = txtPort.Text
        Me.Text = String.Format("Arduino Serial Communication - {0}", selPort)
        SPSetup()
    End Sub

    Public Sub startTeesnyButton_Click(ByVal sender As System.Object, ByVal e As System.EventArgs) Handles startTeesnyButton.Click
        start_teensy_communications()


        'If Timer2.Enabled = False Then
        '    set_temperature()
        '    Timer2.Interval = Int(dataIntervalText.Text)
        '    Timer2.Enabled = True
        '    startTeesnyButton.Text = "Click to Stop"
        'Else
        '    Timer2.Enabled = False
        '    startTeesnyButton.Text = "Click to Start"
        'End If
        'Count += 1
        'If Count > 100 AndAlso SpeedData IsNot Nothing AndAlso SpeedData.Count > 0 Then
        '    SpeedData.RemoveAt(0)
        '    DirectionData.RemoveAt(0)
        'End If

        ''add random values to the data
        'SpeedData.Add(New Point(Count, Rand.Next(0, 40)))
        'DirectionData.Add(New Point(Count, Rand.Next(0, 3)))

        'DrawChart()


    End Sub

    Public Sub start_teensy_communications()
        If Timer2.Enabled = False Then
            set_temperature()
            Timer2.Interval = Int(dataIntervalText.Text)
            Timer2.Enabled = True
            startTeesnyButton.Text = "Click to Stop"
        Else
            Timer2.Enabled = False
            startTeesnyButton.Text = "Click to Start"
        End If
    End Sub

    Sub DrawChart()
        If temperatures Is Nothing Or temperatures.Count = 0 Then Exit Sub

        'setup the chart
        Chart1.ChartAreas.Clear()
        Chart1.ChartAreas.Add("Default")
        With Chart1.ChartAreas("Default")
            .AxisX.Title = "time (s)"
            .AxisX.Interval = 300
            .AxisX.IsMarginVisible = True
            .AxisX.MajorGrid.LineColor = Color.SkyBlue
            .AxisY.MajorGrid.LineColor = Color.SkyBlue
            .AxisY.Title = "Temperature/Set/Heat-cool"
            .AxisY.Interval = 10
            '.AxisY.RoundAxisV()
            '.AxisY.RoundAxisValues = False
            '.RoundingPlaces = 3;
        End With

        Chart1.Legends.Clear()
        Chart1.Legends.Add("Default")
        'Chart1.Legends("Default").Docking = Docking.Top

        Chart1.Series.Clear()
        Chart1.Series.Add("temperatures")
        Chart1.Series.Add("setTemperature")
        Chart1.Series.Add("heatCool")

        With Chart1.Series(0)
            .BorderWidth = 3
            .Color = Color.Red
            '.axisy.LabelStyle.format = {").00"}

            .ChartType = DataVisualization.Charting.SeriesChartType.Line
        End With

        With Chart1.Series(1)
            .BorderWidth = 3
            .Color = Color.Blue
            .ChartType = DataVisualization.Charting.SeriesChartType.Line
        End With

        With Chart1.Series(2)
            .BorderWidth = 2
            .Color = Color.Black
            .ChartType = DataVisualization.Charting.SeriesChartType.Line
        End With

        For i As Integer = 0 To temperatures.Count - 1
            'temperatures(0).XValue
            ' Dim TestResult As Double = temperatures(i).YValues(0)
            Chart1.Series(0).Points.AddXY(i, temperatures(i))

            Chart1.Series(1).Points.AddXY(i, setTemperature(i).Y)
            Chart1.Series(2).Points.AddXY(i, heatCool(i).Y)
        Next
    End Sub

    Private Sub Timer2_Tick(ByVal sender As System.Object, ByVal e As System.EventArgs) Handles Timer2.Tick

        get_temperature()

        Count += 1
        If Count > 300 AndAlso temperatures IsNot Nothing AndAlso temperatures.Count > 0 Then
            temperatures.RemoveAt(0)
            setTemperature.RemoveAt(0)
            heatCool.RemoveAt(0)
        End If

        'add random values to the data
        temperatures.Add(currentTemperature)
        setTemperature.Add(New Point(Count, currentSetTemperature))
        heatCool.Add(New Point(Count, 10 * currentHeatCool))

        DrawChart()

    End Sub
    Sub set_temperature()
        send_command("set_temp " & setTempText.Text)
    End Sub
    Sub get_temperature()

        send_command("get_temp 1")

        'If Not SerialPort.IsOpen Then
        '    SerialPort.BaudRate = baudRate
        '    SerialPort.PortName = "COM3"
        '    SerialPort.Encoding = System.Text.Encoding.ASCII
        '    'SerialPort.Handshake = IO.Ports.Handshake.None
        '    SerialPort.DataBits = 8
        '    SerialPort.StopBits = 1
        '    SerialPort.Parity = IO.Ports.Parity.None
        '    SerialPort.Open()
        'End If

        'Dim sendText As String = "get_temp 1" & Constants.vbCr
        'SerialPort.Write(sendText)

    End Sub
    Sub send_command(ByVal command As String)
        If selPort = "" Then
            RefreshPorts()

        End If
        If Not SerialPort.IsOpen Then
            SerialPort.BaudRate = baudRate
            SerialPort.PortName = selPort
            SerialPort.Encoding = System.Text.Encoding.ASCII
            'SerialPort.Handshake = IO.Ports.Handshake.None
            SerialPort.DataBits = 8
            SerialPort.StopBits = 1
            SerialPort.Parity = IO.Ports.Parity.None
            SerialPort.Open()
        End If

        Dim sendText As String = command & Constants.vbCr
        SerialPort.Write(sendText)
    End Sub

    Private Sub setTempButton_Click(ByVal sender As System.Object, ByVal e As System.EventArgs) Handles setTempButton.Click
        set_temperature()
        Timer2.Interval = Int(dataIntervalText.Text)
    End Sub

    Private Sub parTextBox_TextChanged(ByVal sender As System.Object, ByVal e As System.EventArgs) Handles parTextBox.TextChanged

    End Sub

    'Private Sub Form1_Load_1(ByVal sender As System.Object, ByVal e As System.EventArgs) Handles MyBase.Load
    '    If Timer2.Enabled = False Then
    '        set_temperature()
    '        Timer2.Interval = Int(dataIntervalText.Text)
    '        Timer2.Enabled = True
    '        Button1.Text = "Click to Stop"
    '    End If


    'End Sub



    Private Sub parSetBotton_Click(ByVal sender As System.Object, ByVal e As System.EventArgs) Handles parSetBotton.Click
        setPar(Val(parTextBox.Text))

    End Sub

    Public Sub setPar(ByVal par As Integer)
        currentSetPar = par
        parTextBox.Text = Str(par)
        send_command("set_par " & Str(par))

    End Sub

    Private Sub TeensyControl_Load_1(ByVal sender As System.Object, ByVal e As System.EventArgs) Handles MyBase.Load

    End Sub
End Class
